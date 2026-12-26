"""Build a local Amiga package hardfile or verify an installed hardfile."""

import argparse
from graphlib import TopologicalSorter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from amitools.fs.ADFSVolume import ADFSVolume
from amitools.fs.blkdev.BlkDevFactory import BlkDevFactory
from amitools.fs.FSString import FSString
from amitools.fs.MetaInfo import MetaInfo


REPO = Path(__file__).resolve().parents[1]
VOLUME = "BCWB-Package"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative_path(text):
    path = PurePosixPath(text)
    if (
        not path.parts or path.is_absolute() or ".." in path.parts
        or path.as_posix() != text or any(char in text for char in ':\\*"\r\n')
    ):
        raise ValueError(f"Invalid package path: {text!r}")
    return path


def literal_operation_path(path):
    return not any(char in path for char in "#?[]()|~'%$`;<>\t\x00")


def seven_zip_program():
    return shutil.which("7z.exe") or str(
        Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "7-Zip" / "7z.exe"
    )


def seven_zip_name(name, encoding):
    """Return the host file name 7-Zip creates for an LhA member name."""
    raw = name.encode(encoding)
    # Windows 7-Zip decodes the bytes with the OEM code page; elsewhere it writes them unchanged.
    return raw.decode("oem", errors="replace") if os.name == "nt" else os.fsdecode(raw)


def archive_members(path, extractor, *, timeout=None):
    if extractor == "7zip":
        command = [seven_zip_program(), "l", "-ba", "-slt", "-sccUTF-8", str(path)]
    else:
        command = ["tar.exe", "--options", "lha:hdrcharset=ISO-8859-1", "-tf", str(path)]
    result = subprocess.run(command, capture_output=True, check=True, timeout=timeout)
    lines = result.stdout.decode("utf-8", errors="replace").splitlines()
    if extractor == "7zip":
        paths = []
        for line in lines:
            if line.startswith("Path = "):
                paths.append(line.removeprefix("Path = "))
            elif line == "Folder = +" and paths:
                paths[-1] += "/"
    else:
        paths = lines
    return [path.replace("\\", "/").removeprefix("./") for path in paths]


def require_exact_member(listed, member):
    matches = [path for path in listed if path.rstrip("/").casefold() == member.casefold()]
    if matches != [member]:
        reason = "Ambiguous" if len(matches) > 1 else "Missing exact"
        raise ValueError(f"{reason} archive member {member}. Supply a reviewed mapping.")


def read_sds_sfx_member(path, member):
    lsar = shutil.which("lsar") or shutil.which("lsar.exe")
    unar = shutil.which("unar") or shutil.which("unar.exe")
    if not lsar or not unar:
        raise FileNotFoundError("SDS archive checks need lsar and unar on PATH.")
    listing = subprocess.run([lsar, "-j", "--", str(path)], capture_output=True, check=True, timeout=30)
    archive = json.loads(listing.stdout)
    if archive.get("lsarFormatName") != "SDS Software SFX":
        raise ValueError(f"Expected an SDS Software self-extractor for {path.name}.")
    entries = archive["lsarContents"]
    require_exact_member([entry["XADFileName"] for entry in entries], member)
    index = next(entry["XADIndex"] for entry in entries if entry["XADFileName"] == member)
    if type(index) is not int or index < 0:
        raise ValueError(f"Invalid SDS archive index for {member}.")
    # Older Windows unar releases interpret "-o -" as a directory name.
    with TemporaryDirectory() as output:
        command = [unar, "-q", "-D", "-o", output, "-i", "--", str(path), str(index)]
        subprocess.run(command, capture_output=True, check=True, timeout=30)
        return (Path(output) / relative_path(member)).read_bytes()


def read_archive_member(path, extractor, member):
    member = relative_path(member).as_posix()
    # 7-Zip treats brackets literally when wildcard matching is disabled with -spd.
    literal_check = member.replace("'", "")
    if extractor == "7zip":
        literal_check = literal_check.replace("[", "").replace("]", "")
    if not literal_operation_path(literal_check):
        raise ValueError(f"Expected a literal archive member path: {member}")
    if extractor == "sds_sfx":
        data = read_sds_sfx_member(path, member)
    else:
        require_exact_member(archive_members(path, extractor, timeout=30), member)
        if extractor == "7zip":
            command = [seven_zip_program(), "x", "-so", "-spd", "-ssc", "-bsp0", "--", str(path), member]
        else:
            command = ["tar.exe", "--options", "lha:hdrcharset=ISO-8859-1", "-xOf", str(path), "--", member]
        data = subprocess.run(command, capture_output=True, check=True, timeout=30).stdout
    if not data:
        raise ValueError(f"No file content in archive member {member}.")
    return data


def load_package(package):
    if relative_path(package).name != package:
        raise ValueError("Use a package ID from the packages directory.")
    return load_manifest(REPO / "packages" / f"{package}.json")


def protection_reason(entry):
    """Return why an entry keeps its hand-reviewed protection, or None."""
    if "protectionReason" not in entry:
        return None
    reason = entry["protectionReason"]
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError(f"Expected a nonempty protectionReason: {entry['path']}")
    return reason


def load_manifest(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    paths = set()
    for entry in data["files"] + data["directories"]:
        key = relative_path(entry["path"]).as_posix().lower()
        if key == "install" or key in paths:
            raise ValueError(f"Reserved or duplicate install path: {entry['path']}")
        paths.add(key)
        protection_reason(entry)
    return data


def extract_archive(source, directory, archive):
    data = source.read_bytes()
    if digest(data) != archive["sha256"]:
        raise ValueError(f"Archive checksum mismatch: {source}")

    if "payloadOffset" in archive:
        offset = archive["payloadOffset"]
        if type(offset) is not int or not 0 < offset < len(data):
            raise ValueError(f"Invalid archive payload offset: {source}")
        with TemporaryDirectory() as scratch:
            payload = Path(scratch) / source.name
            payload.write_bytes(data[offset:])
            extract_payload(payload, directory, archive)
    else:
        extract_payload(source, directory, archive)
    return directory


def extract_payload(source, directory, archive):
    directory.mkdir()
    extractor = archive.get("extractor", "tar")
    if extractor == "amiga-adf":
        device = BlkDevFactory().open(str(source), read_only=True)
        try:
            volume = ADFSVolume(device)
            volume.open()
            for name, node in walk(volume.get_root_dir()):
                destination = directory / relative_path(name)
                if node.is_dir():
                    destination.mkdir()
                elif node.is_file():
                    with destination.open("xb") as stream:
                        stream.write(node.get_file_data())
                    node.flush()
        finally:
            device.close()
        return
    if extractor == "7zip":
        command = [seven_zip_program(), "x", "-y", "-bso0", "-bsp0", f"-o{directory}", str(source)]
    elif extractor == "tar":
        command = [
            "tar.exe", "--options", "lha:hdrcharset=ISO-8859-1", "-xf",
            str(source), "-C", str(directory),
            "--", *(relative_path(name).as_posix() for name in archive.get("members", [])),
        ]
    elif extractor == "lzx":
        lzx = shutil.which("lzx.exe")
        if lzx is None:
            raise FileNotFoundError("Install the Amiga LZX CLI (lzx.exe) and add it to PATH.")
        command = [lzx, "x", str(source), str(directory)]
    else:
        raise ValueError(f"Unknown archive extractor: {extractor}")
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)


def unpack_archives(data, archive_dir, scratch):
    extracted = {}
    for filename, archive in data["archives"].items():
        if relative_path(filename).name != filename:
            raise ValueError(f"Expected an archive filename: {filename}")
        extracted[filename] = extract_archive(archive_dir / filename, scratch / filename, archive)
    nested = data.get("nestedArchives", {})
    if nested:
        nested_scratch = scratch / "nested-archives"
        nested_scratch.mkdir()
        for name, archive in nested.items():
            if relative_path(name).name != name or name in extracted:
                raise ValueError(f"Invalid or duplicate nested archive name: {name}")
            parent = archive["archive"]
            if parent not in extracted and parent not in nested:
                raise ValueError(f"Unknown outer archive for {name}: {parent}")
        dependencies = {name: [archive["archive"]] for name, archive in nested.items()}
        for name in TopologicalSorter(dependencies).static_order():
            if name in extracted:
                continue
            archive = nested[name]
            source = extracted[archive["archive"]] / relative_path(archive["source"])
            extracted[name] = extract_archive(source, nested_scratch / name, archive)
    return extracted


def windows_name(path):
    """Compare names as 7-Zip leaves them on Windows: any case, "_" for what NTFS rejects."""
    return "/".join(re.sub(r'[<>:"|?*]|[. ]$', "_", part) for part in path.parts).casefold()


def windows_named_path(root, source):
    """Find a member that the manifest names as it appears after extraction on Windows."""
    matches = [
        path for path in root.rglob("*")
        if path.is_file() and windows_name(path.relative_to(root)) == windows_name(source)
    ]
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one archive file for {source} in {root}")
    return matches[0]


def verified_sources(data, archive_dir, scratch, *, extracted=None):
    if extracted is None:
        extracted = unpack_archives(data, archive_dir, scratch)
    archives = data["archives"] | data.get("nestedArchives", {})
    for entry in data["files"]:
        archive = entry.get("archive")
        root = REPO if archive is None else extracted[archive]
        source = relative_path(entry["source"])
        archive_options = archives.get(archive, {})
        if archive_options.get("extractor") == "7zip" and "memberEncoding" in archive_options:
            source = relative_path(seven_zip_name(source.as_posix(), archive_options["memberEncoding"]))
        path = root / source
        if archive is not None and not path.is_file():
            path = windows_named_path(root, source)
        content = path.read_bytes()
        transform = entry.get("sourceTransform")
        if transform == "setvnc-decode":
            # Match the publisher's Decode utility for SetVNC.coded.
            content = bytes(byte ^ 0x54 for byte in content)
        elif transform is not None:
            raise ValueError(f"Unknown source transform for {path}: {transform}")
        if digest(content) != entry["sha256"]:
            raise ValueError(f"File checksum mismatch: {path}")
        yield entry, content


def parents(path):
    return [parent for parent in path.parents if parent != PurePosixPath(".")]


def deletion_commands(paths):
    for path in sorted(paths, key=lambda path: (-path.count("/"), path)):
        yield f'IF EXISTS "SYS:{path}"'
        yield f'  Delete "SYS:{path}"'
        yield "ENDIF"


def conversion_commands(change, children):
    before, after = change["before"], change["after"]
    path = before["path"]
    parent, _, name = path.rpartition("/")
    selectors = {"directory": "DIRS", "file": "FILES"}
    old_type, new_type = before["type"], after["type"]
    return [
        f'IF EXISTS "SYS:{path}"',
        "  Set BCWBEntryType unknown",
        f'  Set >NIL: BCWBEntryType `List "SYS:{parent}" PAT "{name}" {selectors[old_type]} LFORMAT "{old_type}"`',
        f'  IF "$BCWBEntryType" EQ "{old_type}"',
        *("    " + command for command in deletion_commands([*children, path])),
        "  ELSE",
        f'    Set >NIL: BCWBEntryType `List "SYS:{parent}" PAT "{name}" {selectors[new_type]} LFORMAT "{new_type}"`',
        f'    IF NOT "$BCWBEntryType" EQ "{new_type}"',
        f'      Echo "Cannot determine the entry type at SYS:{path}"',
        "      Quit 20",
        "    ENDIF",
        "  ENDIF",
        "  Unset BCWBEntryType",
        "ENDIF",
    ]


def installer(data, ordered_dirs, *, removals=(), renames=(), conversions=()):
    owned = {PurePosixPath(entry["path"]) for entry in data["directories"]}
    roots = {path for path in owned if owned.isdisjoint(parents(path))}
    commands = ["FAILAT 5" if removals or renames or conversions else "FAILAT 10"]
    for before, after in renames:
        commands.append(f'Rename "SYS:{before}" TO "SYS:{after}"')
    remaining = set(removals)
    for change in conversions:
        prefix = change["before"]["path"] + "/"
        children = {path for path in remaining if path.startswith(prefix)}
        commands.extend(conversion_commands(change, children))
        remaining -= children
    for path in ordered_dirs:
        if path not in roots and roots.isdisjoint(parents(path)):
            commands.extend([f'IF NOT EXISTS "SYS:{path}"', f'  MakeDir "SYS:{path}"', "ENDIF"])
    for path in sorted(roots):
        commands.append(f'Copy "{VOLUME}:{path}" TO "SYS:{path}" ALL CLONE')
    for entry in data["files"]:
        path = PurePosixPath(entry["path"])
        if roots.isdisjoint(parents(path)):
            commands.append(f'Copy "{VOLUME}:{path}" TO "SYS:{path}" CLONE')
    commands.extend(deletion_commands(remaining))
    commands.append('Echo "Package installation complete."')
    return ("\n".join(commands) + "\n").encode("latin-1")


def metadata(entry):
    return MetaInfo(protect=entry["protection"], comment=FSString(entry["comment"]))


def build(data, archive_dir, output, *, removals=(), renames=(), conversions=()):
    if output.suffix.lower() != ".hdf":
        raise ValueError("The output filename must end in .hdf.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    owned = {PurePosixPath(entry["path"]): entry for entry in data["directories"]}
    directories = set(owned)
    paths = [PurePosixPath(entry["path"]) for entry in data["files"]] + list(owned)
    for path in paths:
        directories.update(parents(path))
    needs_long_names = any(len(part) > 30 for path in paths for part in path.parts)
    ordered_dirs = sorted(directories, key=lambda path: (len(path.parts), path))
    with TemporaryDirectory(dir=output.parent) as folder:
        scratch = Path(folder)
        file_data = list(verified_sources(data, archive_dir, scratch))

        # Leave room for the data blocks, file headers, directories and bitmap.
        blocks = sum((len(content) + 511) // 512 for _, content in file_data)
        overhead = (blocks + 59) // 60 + 4 * len(file_data) + len(directories)
        cylinders = max(512, (blocks + overhead + 255) // 32)
        stage = scratch / "package.hdf"
        device = BlkDevFactory().create(str(stage), force=False, options={"chs": f"{cylinders},1,32"})
        try:
            volume = ADFSVolume(device)
            volume.create(FSString(VOLUME), is_ffs=True, is_longname=needs_long_names)
            nodes = {PurePosixPath("."): volume.get_root_dir()}
            for path in ordered_dirs:
                info = metadata(owned[path]) if path in owned else None
                nodes[path] = nodes[path.parent].create_dir(FSString(path.name), info)
            for entry, content in file_data:
                path = PurePosixPath(entry["path"])
                nodes[path.parent].create_file(FSString(path.name), content, metadata(entry)).flush()
            script = installer(data, ordered_dirs, removals=removals, renames=renames, conversions=conversions)
            volume.write_file(script, FSString("Install"))
            volume.close()
        finally:
            device.close()
        stage.rename(output)
    print(f"Built {output} ({len(file_data)} files).")


def walk(directory, parent=""):
    for node in directory.get_entries():
        path = parent + node.get_file_name().get_unicode_name()
        yield path, node
        if node.is_dir():
            yield from walk(node, path + "/")


def verify(data, hdf):
    expected = {entry["path"]: entry for entry in data["files"] + data["directories"]}
    owned = tuple(
        entry["path"] + "/" for entry in data["directories"] if not entry.get("shared", False)
    )
    differences = []
    device = BlkDevFactory().open(str(hdf), read_only=True)
    try:
        volume = ADFSVolume(device)
        volume.open()
        for path, node in walk(volume.get_root_dir()):
            entry = expected.pop(path, None)
            if entry is None:
                if path.startswith(owned):
                    differences.append(f"Unexpected: {path}")
                continue
            actual = node.get_meta_info()
            if (actual.get_protect(), actual.get_comment_unicode_str()) != (entry["protection"], entry["comment"]):
                differences.append(f"Metadata differs: {path}")
            if node.is_file() != ("sha256" in entry):
                differences.append(f"Entry type differs: {path}")
            elif node.is_file():
                if digest(node.get_file_data()) != entry["sha256"]:
                    differences.append(f"Contents differ: {path}")
                node.flush()
    finally:
        device.close()
    differences.extend(f"Missing: {path}" for path in expected)
    if differences:
        raise ValueError("\n".join(differences))
    print(f"Verified {len(data['files'])} files and {len(data['directories'])} package directories in {hdf}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build_args = commands.add_parser("build")
    build_args.add_argument("package")
    build_args.add_argument("--archives", type=Path, required=True)
    build_args.add_argument("--output", type=Path, required=True)
    verify_args = commands.add_parser("verify")
    verify_args.add_argument("package")
    verify_args.add_argument("--hardfile", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = load_package(args.package)
        if args.command == "build":
            build(data, args.archives.resolve(), args.output.resolve())
        else:
            verify(data, args.hardfile.resolve())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
