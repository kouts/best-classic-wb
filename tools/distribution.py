"""Build a local BestClassicWB ZIP or verify a 2.1.12 installation."""

import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from amitools.fs.ProtectFlags import ProtectFlags
from amitools.fs.FSString import FSString
from package import metadata
import updater_payload

from package import (
    ADFSVolume, BlkDevFactory, REPO, digest, literal_operation_path, load_package, relative_path,
    verified_sources, walk,
)


BASELINE = "2.1.12"
STOCK_SHA256 = "e6bc79df8caf0c1fe559d34bc05a626f29b833e9aaa7e710e65514b56352e5d9"
RELEASE_ROOT = "src/BestClassicWB/"
PAYLOAD = RELEASE_ROOT + "BCWB_Files/"
# AUX is a reserved Windows device name, even with an extension. The existing
# __uae___AUX_info is a different file which also ships under its literal name.
CHECKOUT_NAMES = {PAYLOAD + "Storage/DOSDrivers/AUX.info": PAYLOAD + "Storage/DOSDrivers/AUX_.info"}
README = "BCWB.readme.txt"

# Entries the stock installer derives from the clean AmigaOS disk.
OS_ORIGINS = {
    "S/Startup-Sequence.bak": "S/Startup-Sequence",
    "S/user-startup.bak": "S/User-Startup",
    "Libs/icon.library.bak": "Libs/icon.library",
    "Storage/DataTypes/ilbm.datatype": "Classes/DataTypes/ilbm.datatype",
    "Storage/DataTypes/jpeg.datatype": "Classes/DataTypes/jpeg.datatype",
    "Tools/Commodities/MenuTools": "WBStartup/MenuTools",
    "Tools/Commodities/MenuTools.info": "WBStartup/MenuTools.info",
    "WBStartup/ClickToFront": "Tools/Commodities/ClickToFront",
    "WBStartup/ClickToFront.info": "Tools/Commodities/ClickToFront.info",
    "C/Installer": "System/Installer",
}
RELOCATED_ICONS = {"Tools/Commodities/MenuTools.info", "WBStartup/ClickToFront.info"}
DELETED_DESCRIPTORS = ("Devs/DataTypes/JPEG", "Devs/DataTypes/JPEG.info")
EXECUTE_TARGETS = ("C/FBlit", "C/FText", "C/FPPrefs")
CHECK_ANCHOR = b"; BCWB:FLAG-CHECK"
LEGACY_ANCHOR = b"; BCWB:LEGACY-NAMES"
PROTECTION_ANCHOR = b"; BCWB:CATALOGUE-PROTECTION"
CHECK_MARKERS = ("; Generated: flag check", "; Generated: end of flag check")
LEGACY_MARKERS = ("; Generated: old names", "; Generated: end of old names")
PROTECTION_MARKERS = ("; Generated: flags and comments", "; Generated: end of flags and comments")
# One file of each class the ZIP encodes. The installer reads their flags to see whether UnZip restored them.
FLAG_SENTINELS = {
    0x00: "C/FBlit",
    0x02: "Prefs/Env-Archive/Sys/Workbench.prefs",
    0x20: "C/WBRun",
    0x22: "Libs/icon.library",
    0x40: "C/xadUnF",
    0x42: "Programs/JanoEditor/archive",
}
# ZIP host systems, and the masks Amiga UnZip 5.42 restores exactly from an Amiga-made entry.
# It restores 0x00 from a Unix mode of 755 and 0x02 from 644.
ZIP_AMIGA, ZIP_UNIX = 1, 3
ZIP_UTF8 = 0x800
AMIGA_ENCODED = frozenset({0x01, 0x08, 0x20, 0x22, 0x40, 0x42, 0x80})
RELEASE_HELP = {
    "Locale/Help/" + README + suffix: RELEASE_ROOT + README + suffix
    for suffix in ("", ".info")
}


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def print_json(data):
    print(json.dumps(data, ensure_ascii=True, indent=2))


def stock_layout(path):
    with path.open("rb") as archive:
        if hashlib.file_digest(archive, "sha256").hexdigest() != STOCK_SHA256:
            raise ValueError(f"Expected the published {BASELINE} ZIP: {path}")


def layout_files(zip_file):
    entries = {entry.filename: entry for entry in zip_file.infolist()}
    if len(entries) != len(zip_file.infolist()):
        raise ValueError("Duplicate shipment paths.")
    return {path: entry for path, entry in entries.items() if not entry.is_dir()}


def tracked_sources():
    result = subprocess.run(
        ["git", "-C", str(REPO), "ls-files", "-z", "--", "src/"], check=True,
        stdout=subprocess.PIPE,
    )
    return set(result.stdout.decode("utf-8").rstrip("\0").split("\0"))


def shipment_sources():
    """Map shipped names to tracked paths without exposing checkout aliases on Amiga."""
    sources = {path: path for path in tracked_sources()}
    for member, source in CHECKOUT_NAMES.items():
        if source in sources:
            if member in sources:
                raise ValueError(f"Duplicate checkout paths for {member}")
            sources[member] = sources.pop(source)
    return sources


class AmigaZipInfo(ZipInfo):
    """A development ZIP entry, whose name is stored as the bytes the Amiga is to get.

    Amiga UnZip 5.42 copies a name without the UTF-8 flag unchanged. Python always sets the
    flag, so this overrides a private CPython method, which a unit test pins.
    """
    __slots__ = ()

    def _encodeFilenameFlags(self):
        if any("\x80" <= char <= "\x9f" for char in self.filename):
            raise ValueError(f"Amiga UnZip drops bytes of this name: {self.filename!r}")
        return self.filename.encode("latin-1"), self.flag_bits & ~ZIP_UTF8


def open_shipment(path):
    """Read a ZIP, taking a name without the UTF-8 flag as ISO-8859-1."""
    return ZipFile(path, metadata_encoding="latin-1")


def amiga_name(path):
    """Return the installed spelling of a payload path in a development build."""
    return path


def guest_name(path):
    # Stock Amiga UnZip retained UTF-8 filename bytes and discarded C1 controls.
    raw = path.encode("utf-8").decode("latin-1")
    return "".join(char for char in raw if not 0x80 <= ord(char) <= 0x9F)


def zip_encoding(mask):
    """Return the ZIP host system and external attributes that Amiga UnZip turns into a protection mask."""
    if mask in AMIGA_ENCODED:
        return ZIP_AMIGA, mask << 16
    return ZIP_UNIX, (0o100755 if mask == 0x00 else 0o100644) << 16


def unencodable_files(files):
    """Catalogue files whose flags the ZIP cannot carry, which the installer must set."""
    return [entry for entry in files if entry["protection"] not in AMIGA_ENCODED | {0x00, 0x02}]


def payload_encodings(paths, files):
    """Map each ZIP member that a catalogue entry owns to its encoding."""
    members = payload_members(paths, amiga_name)
    return {
        members[entry["path"].lower()]: zip_encoding(entry["protection"])
        for entry in files if entry["path"].lower() in members
    }


def payload_members(paths, installed_name=guest_name):
    """Map each payload member by its lowercased installed path; by default, as in a stock build."""
    result = {}
    for member in paths:
        if not member.startswith(PAYLOAD):
            continue
        target = installed_name(member.removeprefix(PAYLOAD).rstrip("/")).lower()
        if target in result:
            raise ValueError(f"Duplicate Amiga payload path: {member}")
        result[target] = member
    return result


def directory_additions(catalogue, stock_dirs, additions):
    donors = payload_members(stock_dirs, amiga_name)
    created = {}
    for package_id, package in catalogue.items():
        for entry in package["directories"]:
            template = entry.get("developmentZipTemplate")
            if template is None:
                continue
            path = relative_path(entry["path"]).as_posix()
            member = PAYLOAD + path + "/"
            donor = donors.get(relative_path(template).as_posix().lower())
            if additions is None or donor is None or path.lower() in donors or member in created:
                raise ValueError(f"Invalid development ZIP drawer or template: {path}")
            additions[member] = donor
            created[member] = {
                "package": package_id, "installedPath": path, "zipTemplate": donor,
                "protection": entry["protection"], "comment": entry["comment"],
            }
    for member in created:
        parent = member.rstrip("/").rsplit("/", 1)[0] + "/"
        if parent not in stock_dirs and parent not in created:
            raise ValueError(f"No declared parent drawer for {member}")
    return created


def catalogue_contents(archive_dir, temporary, members, stock_dirs, *, installed_name,
                       additions=None, removals=None):
    catalogue = {path.stem: load_package(path.stem) for path in sorted((REPO / "packages").glob("*.json"))}
    stock_paths = members | payload_members(stock_dirs, installed_name)
    for package_id, package in catalogue.items():
        if package["baseline"] != BASELINE:
            raise ValueError(f"{package_id} targets a different baseline.")
        for path in package.get("developmentZipRemovals", []):
            member = stock_paths.get(relative_path(path).as_posix().lower())
            if removals is None or member is None or member in removals:
                raise ValueError(f"Invalid development ZIP removal: {path}")
            removals.add(member)

    created = directory_additions(catalogue, stock_dirs, additions)
    replacements = {}
    metadata = dict(created)
    for package_id, package in catalogue.items():
        scratch = temporary / package_id
        scratch.mkdir()
        for entry, content in verified_sources(package, archive_dir, scratch):
            path = installed_name(entry["path"])
            target = path.lower()
            rename_from = entry.get("developmentZipRenameFrom")
            if rename_from and (removals is None or target in members):
                raise ValueError(f"Invalid development ZIP rename: {path}")
            if target in members:
                member = members[target]
            else:
                template = rename_from or entry.get("developmentZipTemplate")
                if additions is None or not template:
                    raise ValueError(f"No shipped payload member for SYS:{path}")
                member = PAYLOAD + relative_path(path).as_posix()
                donor = members.get(relative_path(template).as_posix().lower())
                drawer = member.rsplit("/", 1)[0] + "/"
                old_member = stock_paths.get(target, "")
                converts_drawer = old_member.endswith("/") and old_member in removals
                needs_metadata = drawer in created or converts_drawer
                checkout = REPO / CHECKOUT_NAMES.get(member, member)
                if (donor is None or (drawer not in stock_dirs and drawer not in created)
                        or (not needs_metadata and not rename_from and donor.rsplit("/", 1)[0] + "/" != drawer)
                        or not checkout.is_file() or checkout.read_bytes() != content):
                    raise ValueError(f"Invalid development ZIP input or template: {member}")
                if needs_metadata:
                    metadata[member] = {field: entry[field] for field in ("protection", "comment")}
                    metadata[member]["installedPath"] = path
                additions[member] = donor
                if rename_from:
                    if donor in removals:
                        raise ValueError(f"Conflicting development ZIP rename: {donor}")
                    removals.add(donor)
            if member in replacements:
                raise ValueError(f"Conflicting package ownership: {member}")
            source = {
                "kind": "package", "package": package_id, "source": entry["source"],
                "archive": entry.get("archive"), "installedPath": path,
            }
            if "sourceTransform" in entry:
                source["sourceTransform"] = entry["sourceTransform"]
            replacements[member] = (content, source)
    if removals and replacements.keys() & removals:
        raise ValueError("Removed stock members cannot also be supplied by a package.")
    return replacements, created, metadata


def shell_path(path):
    """Quote a SYS: path for a command that reads its argument as an AmigaDOS pattern."""
    if not literal_operation_path(re.sub(r"[#?()\[\]|~%']", "", path)) or any(char in path for char in '*"\r\n'):
        raise ValueError(f"Unsafe path for the installer script: SYS:{path}")
    return '"SYS:' + re.sub(r"([#?()\[\]|~%'])", r"'\1", path) + '"'


def comment_command(path, comment):
    if (not isinstance(comment, str) or any(char in comment for char in "\0\r\n")
            or len(comment.encode("latin-1")) > 79):
        raise ValueError(f"Invalid Amiga comment for SYS:{path}")
    comment = "".join("*" + char if char in '*"$`' else char for char in comment)
    return f'FileNote {shell_path(path)} "{comment}"'


def protect_commands(path, mask):
    if type(mask) is not int or not 0 <= mask <= 255:
        raise ValueError(f"Invalid Amiga protection for SYS:{path}")
    flags = ProtectFlags(mask).short_str()
    commands = [f'Protect {shell_path(path)} FLAGS {flags or "d"}']
    if not flags:
        commands.append(f'Protect {shell_path(path)} FLAGS -d')
    return commands


def add_install_metadata(contents, metadata):
    anchor = b'COPY "BCWB_Files" TO SYS: ALL BUF 10'
    lines = contents.splitlines(keepends=True)
    copies = [index for index, line in enumerate(lines) if line.rstrip(b"\r\n") == anchor]
    if len(copies) != 1:
        raise ValueError("Expected one BCWB payload copy before setting development metadata.")
    insert_at = copies[0] + 1
    newline = b"\r\n" if lines[copies[0]].endswith(b"\r\n") else b"\n"
    commands = ["FAILAT 5"]
    for member, entry in sorted(metadata.items()):
        if member.endswith("/"):
            target = entry["installedPath"]
            commands.extend([f'IF NOT EXISTS "SYS:{target}"', f'  MakeDir "SYS:{target}"', "ENDIF"])
    for member, entry in sorted(metadata.items(), key=lambda item: (-item[0].rstrip("/").count("/"), item[0])):
        path = entry["installedPath"]
        if not literal_operation_path(path):
            raise ValueError(f"Invalid development ZIP metadata for SYS:{path}")
        commands.append(comment_command(path, entry["comment"]))
        commands.extend(protect_commands(path, entry["protection"]))
    commands.append("FAILAT 10")
    lines[copies[0]] = anchor + newline
    lines[insert_at:insert_at] = [command.encode("latin-1") + newline for command in commands]
    return b"".join(lines)


def flag_sentinels(files):
    """Return the sentinel of each protection class the ZIP carries, checked against the catalogue."""
    masks = {entry["path"]: entry["protection"] for entry in files}
    used = set(masks.values()) - {entry["protection"] for entry in unencodable_files(files)}
    sentinels = {}
    for mask in sorted(used):
        path = FLAG_SENTINELS.get(mask)
        if masks.get(path) != mask:
            raise ValueError(f"No flag sentinel with protection {mask:#04x} in the catalogue: {path}")
        sentinels[mask] = path
    return sentinels


def protection_script(files, drawers):
    """Generate the installer's flag check, and the flags and comments it sets after copying."""
    files = sorted(files, key=lambda entry: entry["path"])
    check = ["Set BCWBRepairFlags 0"]
    for mask, path in flag_sentinels(files).items():
        check.extend([
            f'Set BCWBFlags `List BCWB_Files/{path} LFORMAT "%A"`',
            f'IF NOT "$BCWBFlags" EQ "{ProtectFlags(mask)}"',
            "  Set BCWBRepairFlags 1",
            "ENDIF",
        ])
    check.extend([
        'IF "$BCWBRepairFlags" EQ "1"',
        '  ECHO "Files were not unpacked with UnZip; flags will be repaired after copying."',
        "ENDIF",
        "Unset BCWBFlags",
    ])
    # UnZip restores no comments, and the ZIP cannot carry every mask.
    always = [command for entry in unencodable_files(files)
              for command in protect_commands(entry["path"], entry["protection"])]
    always.extend(comment_command(entry["path"], entry["comment"]) for entry in files if entry["comment"])
    # Another tool may have set any flags, so the repair covers every file and drawer.
    repair = ["Resident C:Protect PURE"]
    for entry in sorted([*files, *drawers], key=lambda entry: entry["path"]):
        repair.extend(protect_commands(entry["path"], entry["protection"]))
    repair.append("Resident Protect REMOVE")
    return {"check": check, "always": always, "repair": repair}


def legacy_script(files, drawers):
    """Delete what older installs left under the garbled names of accented paths.

    Those installs have the name guest_name() gives. Drawers go last, deepest first, and only
    when empty, so a drawer with a user's files stays.
    """
    current = {entry["path"].lower() for entry in [*files, *drawers]}

    def old_paths(entries):
        for entry in entries:
            old = guest_name(entry["path"])
            if old == entry["path"]:
                continue
            if (not literal_operation_path(old) or any(char in old for char in '*"\r\n')
                    or old.lower() in current):
                raise ValueError(f"Unsafe old path for the installer script: SYS:{old}")
            yield old

    ordered = [*sorted(old_paths(files)), *sorted(old_paths(drawers), key=lambda path: (-path.count("/"), path))]
    commands = []
    for path in ordered:
        commands.extend([f'IF EXISTS "SYS:{path}"', f'  Delete "SYS:{path}" QUIET', "ENDIF"])
    return ["FAILAT 21", *commands, "FAILAT 10"] if commands else []


def generated_blocks(files, drawers):
    """Return the three blocks that replace the installer's anchors, and the size of each part."""
    parts = protection_script(files, drawers)
    check = [CHECK_MARKERS[0], *parts["check"], CHECK_MARKERS[1]]
    protection = [
        PROTECTION_MARKERS[0], *parts["always"],
        'IF "$BCWBRepairFlags" EQ "1"', *("  " + command for command in parts["repair"]), "ENDIF",
        "Unset BCWBRepairFlags", PROTECTION_MARKERS[1],
    ]
    old_names = legacy_script(files, drawers)
    legacy = [LEGACY_MARKERS[0], *old_names, LEGACY_MARKERS[1]]
    encode = [[command.encode("latin-1") for command in block] for block in (check, legacy, protection)]
    return encode, {"legacy": len(old_names), **{name: len(commands) for name, commands in parts.items()}}


def add_catalogue_protection(contents, files, drawers):
    lines = contents.splitlines(keepends=True)
    blocks, counts = generated_blocks(files, drawers)
    for anchor, block in zip((CHECK_ANCHOR, LEGACY_ANCHOR, PROTECTION_ANCHOR), blocks, strict=True):
        anchors = [index for index, line in enumerate(lines) if line.rstrip(b"\r\n") == anchor]
        if len(anchors) != 1:
            raise ValueError(f"Expected one {anchor.decode('ascii')} anchor in the BCWB installer.")
        newline = b"\r\n" if lines[anchors[0]].endswith(b"\r\n") else b"\n"
        lines[anchors[0]:anchors[0] + 1] = [command + newline for command in block]
    return b"".join(lines), counts


def split_protection(contents):
    """Split a built installer into its other lines and its generated blocks."""
    lines = contents.splitlines(keepends=True)
    text = [line.rstrip(b"\r\n") for line in lines]
    spans = []
    for markers in (CHECK_MARKERS, LEGACY_MARKERS, PROTECTION_MARKERS):
        found = [[index for index, line in enumerate(text) if line == marker.encode("ascii")]
                 for marker in markers]
        if any(len(indexes) != 1 for indexes in found) or found[0][0] > found[1][0]:
            raise ValueError("Expected each generated block once in the BCWB installer.")
        spans.append((found[0][0], found[1][0] + 1))
    if any(end > start for (_, end), (start, _) in zip(spans, spans[1:])):
        raise ValueError("The generated blocks are out of order in the BCWB installer.")
    edges = [0, *(edge for span in spans for edge in span), len(lines)]
    outside = tuple(lines[start:end] for start, end in zip(edges[::2], edges[1::2]))
    return outside, [text[start:end] for start, end in spans]


def catalogue_manifests():
    return [load_package(path.stem) for path in sorted((REPO / "packages").glob("*.json"))]


def catalogue_files(manifests):
    return [entry for manifest in manifests for entry in manifest["files"]]


def catalogue_drawers(manifests):
    """Return the declared drawers, and the undeclared parents of catalogue paths with default flags."""
    drawers = {entry["path"].lower(): entry for manifest in manifests for entry in manifest["directories"]}
    for manifest in manifests:
        for entry in manifest["files"] + manifest["directories"]:
            for parent in PurePosixPath(entry["path"]).parents:
                if parent.parts:
                    drawers.setdefault(str(parent).lower(), {"path": str(parent), "protection": 0})
    return list(drawers.values())


def compare_zip(expected, rebuilt, *, check_contents=True, additions=None, removals=(), encodings=None,
                amiga_names=False):
    with open_shipment(expected) as stock, open_shipment(rebuilt) as candidate:
        a, b = layout_files(stock), layout_files(candidate)
        additions = additions or {}
        removals = set(removals)
        encodings = encodings or {}
        stock_paths = set(stock.namelist())
        if (additions.keys() & stock_paths or not set(additions.values()) <= stock_paths
                or not removals <= stock_paths
                or any(name.endswith("/") != donor.endswith("/") for name, donor in additions.items())):
            raise ValueError("Invalid development ZIP template mapping.")
        if ((stock_paths - removals) | additions.keys()) != set(candidate.namelist()):
            raise ValueError("Shipment paths differ from the expected layout.")
        for name in candidate.namelist():
            before = stock.getinfo(additions.get(name, name))
            after = candidate.getinfo(name)
            host, attributes = encodings.get(name, (before.create_system, before.external_attr))
            utf8 = 0 if amiga_names else before.flag_bits & ZIP_UTF8
            if (attributes, host, before.extra, utf8) != (
                after.external_attr, after.create_system, after.extra, after.flag_bits & ZIP_UTF8
            ):
                raise ValueError(f"ZIP attributes differ: {name}")
            if check_contents and name in a and stock.read(name) != candidate.read(name):
                raise ValueError(f"Shipment contents differ: {name}")
    return len(b)


def build_from_sources(output, *, version=None):
    """Build the current distribution from checked-out files and catalogue metadata."""
    ledger_path = output.with_suffix(".sources.json")
    if output.suffix.lower() != ".zip":
        raise ValueError("The output filename must end in .zip.")
    if output.exists() or ledger_path.exists():
        raise FileExistsError("Choose an unused output name.")

    package_paths = sorted((REPO / "packages").glob("*.json"))
    packages = [(path.stem, load_package(path.stem)) for path in package_paths]
    manifests = [package for _, package in packages]
    files = catalogue_files(manifests)
    drawers = catalogue_drawers(manifests)
    package_by_path = {entry["path"].lower(): name for name, package in packages for entry in package["files"]}
    tracked = shipment_sources()
    payload = {path.lower(): path for path in tracked if path.startswith(PAYLOAD)}
    if len(payload) != sum(path.startswith(PAYLOAD) for path in tracked):
        raise ValueError("Duplicate case-insensitive payload paths in src.")
    owners = {}
    for entry in files:
        key = (PAYLOAD + relative_path(entry["path"]).as_posix()).lower()
        if key in owners:
            raise ValueError(f"Duplicate package ownership: {entry['path']}")
        if key not in payload:
            raise ValueError(f"Missing checked-out payload: {entry['path']}")
        path = payload[key]
        content = (REPO / tracked[path]).read_bytes()
        if digest(content) != entry["sha256"]:
            raise ValueError(f"File checksum mismatch: {path}")
        owners[key] = entry
    if payload.keys() != owners.keys():
        raise ValueError(f"Unowned checked-out payload: {sorted(payload.keys() - owners.keys())}")

    generated = {}
    if version is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        for path, data in updater_payload.build_payload(version, output.parent).items():
            member = PAYLOAD + updater_payload.media_path(path)
            if member.lower() in owners or (PAYLOAD + path).lower() in owners:
                raise ValueError(f"Updater path already owned by a package: {path}")
            generated[member] = data
            tracked[member] = None
            entry = {"path": path, "protection": updater_payload.PROTECTION[path], "comment": ""}
            files.append(entry | {"path": updater_payload.media_path(path)})
            owners[member.lower()] = entry

    # Derive all parents, retaining the checked-out case, and include explicitly
    # declared empty drawers. Amiga filenames are compared case-insensitively.
    directories = {"src": "src/"}
    for path in sorted(tracked):
        for parent in PurePosixPath(path).parents:
            if parent.parts and str(parent) != "src":
                directories.setdefault(str(parent).lower(), str(parent) + "/")
    for entry in drawers:
        path = PAYLOAD + relative_path(entry["path"]).as_posix()
        for parent in (PurePosixPath(path), *PurePosixPath(path).parents):
            if parent.parts and str(parent).startswith(PAYLOAD.rstrip("/")):
                directories.setdefault(str(parent).lower(), str(parent) + "/")

    installer = RELEASE_ROOT + "BCWB"
    if installer not in tracked:
        raise ValueError("Missing BCWB installer")
    # Default drawer flags are carried by the ZIP. Explicitly create empty
    # drawers (COPY may omit them) and apply non-default drawer metadata.
    declared_drawers = [entry for manifest in manifests for entry in manifest["directories"]]
    all_paths = [entry["path"].lower() for entry in files + declared_drawers]
    metadata = {}
    for entry in declared_drawers:
        prefix = entry["path"].lower() + "/"
        empty = not any(path.startswith(prefix) for path in all_paths)
        if empty or entry["protection"] != 0 or entry.get("comment", ""):
            metadata[PAYLOAD + entry["path"] + "/"] = {
                "installedPath": entry["path"], "protection": entry["protection"],
                "comment": entry.get("comment", ""),
            }
    ledger = {}
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as scratch:
        staged = Path(scratch) / output.name
        with ZipFile(staged, "x") as archive:
            for path in sorted(directories.values()):
                info = AmigaZipInfo(path, (1980, 1, 1, 0, 0, 0))
                info.create_system, info.external_attr = ZIP_UNIX, (0o40755 << 16) | 0x10
                archive.writestr(info, b"")
            for path in sorted(tracked):
                content = generated[path] if path in generated else (REPO / tracked[path]).read_bytes()
                entry = owners.get(path.lower())
                source = {"kind": "package" if entry else "installer_assets", "source": tracked[path]}
                if path in generated:
                    source = {"kind": "updater", "installedPath": entry["path"]}
                elif entry:
                    source.update(package=package_by_path[entry["path"].lower()],
                                  installedPath=entry["path"], archive=entry.get("archive"))
                if path == installer:
                    if metadata:
                        content = add_install_metadata(content, metadata)
                    content, parts = add_catalogue_protection(content, files, drawers)
                    if version is not None:
                        content = updater_payload.finalize_installer(content)
                    source["metadataEntries"] = sorted(metadata)
                    source["protection"] = {**parts, "sentinels": list(flag_sentinels(files).values()),
                                            "unencodable": [e["path"] for e in unencodable_files(files)]}
                info = AmigaZipInfo(path, (1980, 1, 1, 0, 0, 0))
                info.create_system, info.external_attr = zip_encoding(entry["protection"] if entry else 2)
                info.compress_type = ZIP_DEFLATED
                archive.writestr(info, content)
                ledger[path] = {**source, "sha256": digest(content)}
        write_json(Path(scratch) / ledger_path.name, {
            "development": True, "packageFiles": len(owners) - len(generated), "files": ledger,
            **({"version": version} if version is not None else {}),
            "directories": sorted(directories.values()),
        })
        staged.replace(output)
        (Path(scratch) / ledger_path.name).replace(ledger_path)
    print(f"Built {len(tracked)} files from src and package manifests: {output}")


def build_hdf_from_sources(output, *, version=None):
    """Create an Amiga installer filesystem using the verified source build."""
    if output.suffix.lower() != ".hdf":
        raise ValueError("The output filename must end in .hdf.")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifests = catalogue_manifests()
    files = {entry["path"].lower(): entry for entry in catalogue_files(manifests)}
    drawers = {entry["path"].lower(): entry for entry in catalogue_drawers(manifests)}
    with TemporaryDirectory(dir=output.parent) as scratch:
        scratch = Path(scratch)
        zip_path = scratch / "source.zip"
        build_from_sources(zip_path, version=version)
        if version is not None:
            for name, mask in updater_payload.PROTECTION.items():
                files[updater_payload.media_path(name).lower()] = {"protection": mask}
        with open_shipment(zip_path) as archive:
            entries = archive.infolist()
            paths = [PurePosixPath(entry.filename.rstrip("/")).relative_to("src") for entry in entries]
            blocks = sum((entry.file_size + 511) // 512 for entry in entries)
            cylinders = max(512, (blocks + (blocks + 59) // 60 + 4 * len(entries) + 255) // 32)
            stage = scratch / "installer.hdf"
            device = BlkDevFactory().create(str(stage), force=False, options={"chs": f"{cylinders},1,32"})
            try:
                volume = ADFSVolume(device)
                volume.create(FSString("BCWBInstall"), is_ffs=True,
                              is_longname=any(len(part.encode("latin-1")) > 30 for path in paths for part in path.parts))
                nodes = {PurePosixPath("."): volume.get_root_dir()}
                for entry in sorted((e for e in entries if e.is_dir()), key=lambda e: (e.filename.count("/"), e.filename)):
                    path = PurePosixPath(entry.filename.rstrip("/")).relative_to("src")
                    if path == PurePosixPath("."):
                        continue
                    rel = entry.filename.removeprefix(PAYLOAD).rstrip("/").lower()
                    item = drawers.get(rel) if entry.filename.startswith(PAYLOAD) else None
                    info = metadata({"protection": item["protection"], "comment": item.get("comment", "")}) if item else None
                    nodes[path] = nodes[path.parent].create_dir(FSString(path.name), info)
                for entry in entries:
                    if entry.is_dir(): continue
                    path = PurePosixPath(entry.filename).relative_to("src")
                    rel = entry.filename.removeprefix(PAYLOAD).lower()
                    item = files.get(rel) if entry.filename.startswith(PAYLOAD) else None
                    info = metadata({"protection": item["protection"], "comment": item.get("comment", "")}) if item else metadata({"protection": 2, "comment": ""})
                    nodes[path.parent].create_file(FSString(path.name), archive.read(entry), info).flush()
                volume.close()
            finally:
                device.close()
        stage.replace(output)
    print(f"Built installer hardfile {output}")


def build(stock_path, archive_dir, output, *, development=False):
    stock_layout(stock_path)
    ledger_path = output.with_suffix(".sources.json")
    if output.suffix.lower() != ".zip":
        raise ValueError("The output filename must end in .zip.")
    if output.exists() or ledger_path.exists():
        raise FileExistsError("Choose an unused output name.")
    output.parent.mkdir(parents=True, exist_ok=True)
    installed_name = amiga_name if development else guest_name
    with TemporaryDirectory(dir=output.parent) as scratch, open_shipment(stock_path) as stock:
        scratch = Path(scratch)
        members = layout_files(stock)
        files = set(shipment_sources())
        additions = {}
        removals = set()
        stock_drawers = {entry.filename for entry in stock.infolist() if entry.is_dir()}
        replacements, created, metadata = catalogue_contents(
            archive_dir, scratch, payload_members(members, installed_name), stock_drawers,
            installed_name=installed_name,
            additions=additions if development else None, removals=removals if development else None,
        )
        layout = (set(stock.namelist()) - removals) | additions.keys()
        for drawer in removals & stock_drawers:
            if any(member.startswith(drawer) for member in layout):
                raise ValueError(f"Removed drawer still has payload entries: {drawer}")
        expected = {path for path in layout if not path.endswith("/")}
        if files != expected:
            raise ValueError(
                f"Checkout paths differ from expected. Extra: {sorted(files - expected)}; "
                f"missing: {sorted(expected - files)}"
            )
        manifests = catalogue_manifests() if development else []
        entries = catalogue_files(manifests)
        encodings = payload_encodings(layout, entries)

        def zip_entry(template, path):
            entry = copy(template)
            entry.filename = entry.orig_filename = path
            if development:
                entry.__class__ = AmigaZipInfo
            if path in encodings:
                entry.create_system, entry.external_attr = encodings[path]
            return entry

        staged = scratch / output.name
        ledger = {}
        with ZipFile(staged, "x") as rebuilt:
            rebuilt.comment = stock.comment
            for entry in stock.infolist():
                path = entry.filename
                if path in removals:
                    continue
                if entry.is_dir():
                    rebuilt.writestr(zip_entry(entry, path), b"")
                    continue
                if path in replacements:
                    content, source = replacements[path]
                else:
                    if path.startswith(PAYLOAD):
                        raise ValueError(f"No catalogue owner for payload member: {path}")
                    content = (REPO / relative_path(path)).read_bytes()
                    source = {"kind": "installer_assets" if development else "stock_installer_assets", "source": path}
                    if path == RELEASE_ROOT + "BCWB" and development:
                        if metadata:
                            content = add_install_metadata(content, metadata)
                            source["metadataEntries"] = sorted(metadata)
                        content, parts = add_catalogue_protection(content, entries, catalogue_drawers(manifests))
                        source["protection"] = {
                            **parts, "sentinels": list(flag_sentinels(entries).values()),
                            "unencodable": [entry["path"] for entry in unencodable_files(entries)],
                        }
                if not development and content != stock.read(path):
                    raise ValueError(f"Reconstructed contents differ from {BASELINE}: {path}")
                ledger[path] = {**source, "sha256": digest(content)}
                rebuilt.writestr(zip_entry(entry, path), content)
            for path, donor in sorted(additions.items()):
                if path in created:
                    content = b""
                else:
                    content, source = replacements[path]
                    ledger[path] = {**source, "sha256": digest(content), "zipTemplate": donor}
                rebuilt.writestr(zip_entry(stock.getinfo(donor), path), content)
        count = compare_zip(
            stock_path, staged, check_contents=not development, additions=additions, removals=removals,
            encodings=encodings, amiga_names=development,
        )
        staged_ledger = scratch / ledger_path.name
        write_json(staged_ledger, {
            "baseline": BASELINE, "referenceZipSha256": STOCK_SHA256,
            **({"development": True} if development else {}),
            "packageFiles": len(replacements), "files": ledger,
            "directories": [item.filename for item in stock.infolist()
                            if item.is_dir() and item.filename not in removals] + sorted(created),
            **({"directoryAdditions": created} if created else {}),
        })
        staged.rename(output)
        staged_ledger.rename(ledger_path)
    kind = "development" if development else "stock-matching"
    print(f"Built {count} {kind} files, including {len(replacements)} from the catalogue.")
    print(f"Source ledger: {ledger_path}")


def disk_inventory(hdf):
    device = BlkDevFactory().open(str(hdf), read_only=True)
    try:
        volume = ADFSVolume(device)
        volume.open()
        entries = {}
        for path, node in walk(volume.get_root_dir()):
            info = node.get_meta_info()
            metadata = {"protection": info.get_protect(), "comment": info.get_comment_unicode_str()}
            if node.is_file():
                data = node.get_file_data()
                entries[path] = dict(metadata, type="file", bytes=len(data), sha256=digest(data))
                node.flush()
            elif node.is_dir():
                entries[path] = dict(metadata, type="directory")
            else:
                raise ValueError(f"Unsupported entry: {path}")
        return volume.get_volume_name().get_unicode(), entries
    finally:
        device.close()


def changes(before, after):
    return {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed": sorted(path for path in before.keys() & after.keys() if before[path] != after[path]),
    }


def trace_installed(clean, installed, ledger):
    source_ledger = ledger["files"]
    spelling = amiga_name if ledger.get("development") else guest_name
    sources = {target: source_ledger[member] for target, member in payload_members(source_ledger, spelling).items()}
    if "version" in ledger:
        marker = sources.pop(updater_payload.INSTALL_MARKER.lower(), None)
        if marker is not None:
            sources[updater_payload.VERSION_FILE.lower()] = marker
    directories = payload_members(ledger.get("directories", []), spelling)
    for target, member in RELEASE_HELP.items():
        sources[target.lower()] = source_ledger[member]
    paths = changes(clean, installed)
    result = {}
    for path in paths["added"] + paths["changed"]:
        target = installed[path]
        if target["type"] == "directory":
            directory = directories.get(path.lower())
            result[path] = (
                {"kind": "stock_payload_directory", "source": directory}
                if directory else {"kind": "stock_installer_directory"}
            )
            continue
        source = sources.get(path.lower())
        if source and source["sha256"] == target["sha256"]:
            result[path] = source
            continue
        origin = OS_ORIGINS.get(path)
        if origin in clean and clean[origin].get("sha256") == target["sha256"]:
            result[path] = {"kind": "stock_installer_os_operation", "source": origin}
            continue
        prior = clean.get(path)
        if prior and prior.get("sha256") == target["sha256"]:
            result[path] = {"kind": "stock_installer_metadata_change", "source": path}
            continue
        result[path] = {"kind": "unattributed", "sha256": target["sha256"]}
    return {"installedChanges": result, "removedByStockInstaller": paths["removed"]}


def installer_operations(clean_label, clean, label, installed, trace, *, asset_kind="stock_installer_assets"):
    """Validate the terminal effects of the stock installer actions."""
    origins = trace["installedChanges"]
    removed = {}
    operations = [{"action": "relabel", "target": "SYS:", "before": clean_label, "after": label}]
    if label != "OS3.2":
        raise ValueError(f"The stock installer must leave the OS3.2 label: {label}")
    for target, origin in OS_ORIGINS.items():
        if target.endswith(".bak"):
            action = "rename_to_backup"
        elif target.startswith("Storage/"):
            action = "rename_to_storage"
        elif target == "C/Installer":
            action = "copy_clone"
        else:
            action = "copy_then_delete"
        before, after = clean[origin], installed[target]
        item = {"action": action, "source": origin, "target": target, "cleanEntry": before}
        if target in RELOCATED_ICONS:
            if origins[target]["kind"] != "package" or before["sha256"] == after["sha256"]:
                raise ValueError(f"Expected BCWB to replace the relocated OS icon: {target}")
            item["replacedAtDestinationBy"] = origins[target]
        elif before != after:
            raise ValueError(f"Clean OS content or metadata differs at {target}")
        if origin not in installed:
            removed[origin] = {"action": action, "target": target}
        elif target == "C/Installer":
            if installed[origin] != before:
                raise ValueError(f"Original Installer changed at {origin}")
        else:
            if origins[origin]["kind"] != "package" or installed[origin]["sha256"] == before["sha256"]:
                raise ValueError(f"Expected BCWB to replace the moved OS file: {origin}")
            item["replacedAtSourceBy"] = origins[origin]
        item["installedEntry"] = after
        operations.append(item)
    for path in DELETED_DESCRIPTORS:
        removed[path] = {"action": "delete_force"}
        operations.append({"action": "delete_force", "source": path, "cleanEntry": clean[path]})
    if set(removed) != set(trace["removedByStockInstaller"]):
        raise ValueError("Literal-path removals differ from the stock installer actions.")
    for path, member in RELEASE_HELP.items():
        if origins[path] != {
            "kind": asset_kind, "source": member, "sha256": installed[path]["sha256"],
        }:
            raise ValueError(f"Expected the installer to copy the release help asset to {path}")
        operations.append({"action": "copy_release_asset", "source": member, "target": path,
                           "installedEntry": installed[path]})
    for path in EXECUTE_TARGETS:
        if origins[path]["kind"] != "package" or installed[path]["protection"] != 0:
            raise ValueError(f"Expected mask 0 from the stock PROTECT +e at {path}")
        operations.append({"action": "protect_add_execute", "target": path,
                           "installedEntry": installed[path]})
    return operations, removed


def verify_ownership(installed, trace, removed, *, spelling=guest_name):
    """Assign each material install change one final owner."""
    owners = {}
    namespaces = {}
    overlaps = {}

    def claim(path, owner):
        previous = namespaces.setdefault(path.lower(), path)
        if previous != path or path in owners:
            overlaps.setdefault(path, [owners[previous]]).append(owner)
        else:
            owners[path] = owner

    for manifest in sorted((REPO / "packages").glob("*.json")):
        package = load_package(manifest.stem)
        for key in ("files", "directories"):
            for entry in package[key]:
                path = spelling(entry["path"])
                expected_type = "file" if key == "files" else "directory"
                if installed[path]["type"] != expected_type or any(
                    installed[path].get(field) != entry.get(field)
                    for field in ("protection", "comment", "sha256")
                ):
                    raise ValueError(f"Catalogue metadata or contents differ at {path}")
                if key == "files":
                    source = trace["installedChanges"].get(path, {})
                    if source.get("kind") != "package" or source.get("package") != manifest.stem:
                        raise ValueError(f"Catalogue owner is missing from the installed source trace: {path}")
                claim(path, manifest.stem)

    for path, source in trace["installedChanges"].items():
        if source["kind"] == "updater" and (path in updater_payload.PROTECTION or path == updater_payload.TLS_DIR):
            claim(path, "BCWBUpdate")
        elif source["kind"] in ("stock_installer_assets", "stock_installer_os_operation",
                              "installer_assets", "installer_generated"):
            claim(path, "stock_installer")
    # A literal removal can share its AmigaDOS name with a final, differently cased entry.
    for path in removed:
        if path in owners:
            overlaps.setdefault(path, [owners[path]]).append("stock_installer")

    changed = trace["installedChanges"]
    unexplained = sorted(changed.keys() - owners.keys())
    counts = Counter((installed[path]["type"], owners[path] == "stock_installer")
                     for path in changed.keys() & owners.keys())
    return {
        "counts": {
            "cataloguedChangedFiles": counts["file", False],
            "cataloguedChangedDirectories": counts["directory", False],
            "installerOwnedFiles": counts["file", True],
            "installerOwnedDirectories": counts["directory", True],
            "literalRemovals": len(removed),
            "totalPaths": sum(counts.values()) + len(removed),
        },
        "unchangedCataloguePaths": sorted(owners.keys() - changed.keys()),
        "unexplainedPaths": unexplained,
        "ownershipOverlaps": overlaps,
    }


def verify_install(clean_hdf, stock_hdf, installed_hdf, ledger, report):
    clean_label, clean = disk_inventory(clean_hdf)
    stock_label, stock = disk_inventory(stock_hdf)
    label, installed = disk_inventory(installed_hdf)
    delta = changes(stock, installed)
    details = {
        "baseline": BASELINE,
        "cleanVolume": clean_label,
        "stockVolume": stock_label,
        "rebuiltVolume": label,
        "installedEntries": len(installed),
        "stockToRebuilt": delta,
    }
    if stock_label != label or any(delta.values()):
        write_json(report, details)
        raise ValueError(f"The installed system differs from stock. See {report}.")
    sources = json.loads(ledger.read_text(encoding="utf-8"))
    if sources["baseline"] != BASELINE or sources["referenceZipSha256"] != STOCK_SHA256:
        raise ValueError("The source ledger targets a different baseline.")
    trace = trace_installed(clean, installed, sources)
    details.update(trace)
    unknown = [path for path, origin in trace["installedChanges"].items()
               if origin["kind"] == "unattributed"]
    details["unattributed"] = unknown
    if unknown:
        write_json(report, details)
        raise ValueError(f"Installed bytes match, but {len(unknown)} new or changed files lack provenance. See {report}.")
    legacy_payload = sorted(path for path, source in sources["files"].items()
                            if source["kind"] == "pinned_release_payload")
    if legacy_payload:
        # Earlier batch ledgers remain usable for parity and provenance checks.
        details["legacyPayloadWithoutCatalogue"] = legacy_payload
    else:
        try:
            operations, removed = installer_operations(clean_label, clean, label, installed, trace)
            details["installerOperations"] = operations
            details["literalRemovalOrigins"] = removed
            ownership = verify_ownership(installed, trace, removed)
            details["ownership"] = ownership
            if ownership["unexplainedPaths"] or ownership["ownershipOverlaps"]:
                raise ValueError(f"Installed ownership does not reconcile. See {report}.")
        except (KeyError, ValueError) as error:
            details["ownershipValidationError"] = str(error)
            write_json(report, details)
            raise
    write_json(report, details)
    print(f"Stock parity verified for all {len(installed)} installed entries; "
          f"traced {len(trace['installedChanges'])} added or changed paths.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build_args = commands.add_parser("build")
    build_args.add_argument("--stock-zip", type=Path, help="legacy reference build")
    build_args.add_argument("--archives", type=Path, help="package archives for legacy reference build")
    build_args.add_argument("--output", type=Path, required=True)
    build_args.add_argument(
        "--development", action="store_true",
        help="use current package inputs with the legacy reference build",
    )
    hdf_args = commands.add_parser("build-hdf", help="build an unpacked Amiga installer hardfile")
    hdf_args.add_argument("--output", type=Path, required=True)
    for command in (build_args, hdf_args):
        command.add_argument("--version", help="Build BCWBUpdate and install this stable BCWB version.")
    verify_args = commands.add_parser("verify-install")
    for argument in ("clean", "stock", "installed", "ledger", "report"):
        verify_args.add_argument(f"--{argument}", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "build":
            if args.stock_zip:
                if args.version is not None:
                    raise ValueError("BCWBUpdate requires a build from current sources.")
                if not args.archives:
                    raise ValueError("--archives is required with --stock-zip")
                build(args.stock_zip.resolve(), args.archives.resolve(), args.output.resolve(),
                      development=args.development)
            else:
                if args.archives:
                    raise ValueError("--archives requires --stock-zip")
                build_from_sources(args.output.resolve(), version=args.version)
        elif args.command == "build-hdf":
            build_hdf_from_sources(args.output.resolve(), version=args.version)
        else:
            verify_install(args.clean, args.stock, args.installed, args.ledger, args.report)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
