"""Take Amiga protection flags and file comments from the package archives."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from amitools.fs.ADFSVolume import ADFSVolume
from amitools.fs.blkdev.BlkDevFactory import BlkDevFactory
from amitools.fs.FSString import FSString

from package import (
    REPO, load_package, protection_reason, relative_path, unpack_archives, verified_sources, walk, windows_name,
)


HUNK_HEADER = b"\x00\x00\x03\xf3"
ARCHIVED = 0x10
AMIGA_OS = 65  # The LhA header's host system "A".
# Runnable or not, plain, pure or script. Other masks deserve a look.
COMMON_MASKS = {0x00, 0x02, 0x20, 0x22, 0x40, 0x42}
NOT_RUNNABLE = 0x02
KEPT_RUNNABLE = "Kept runnable: earlier runtime fix; the archive marks it not runnable."
STRING = r'"(?:[^"\\]|\\.)*"'
# A JSON object without nested objects, which is how each manifest file entry is written.
# Strings are matched first so that a brace inside one does not start an object.
FLAT_OBJECT = re.compile(r'(\{(?:[^{}"]|' + STRING + r')*\})|' + STRING)


@dataclass
class Decision:
    path: str
    current: dict
    decided: int
    comment: str
    source: str  # "exception", "archive" or "rule"
    detail: str = ""


def usable_comment(comment):
    try:
        return len(comment.encode("latin-1")) <= 79 and not any(char in comment for char in "\0\r\n")
    except UnicodeEncodeError:
        return False


def archive_flags(path, *, payload_offset=None):
    """Return the Amiga mask and comment of every file in an archive, keyed by lowercased name."""
    if payload_offset is not None:
        with TemporaryDirectory() as folder:
            payload = Path(folder) / path.name
            payload.write_bytes(path.read_bytes()[payload_offset:])
            return archive_flags(payload)
    lsar = shutil.which("lsar") or shutil.which("lsar.exe")
    if not lsar:
        raise FileNotFoundError("Reading Amiga file flags needs lsar on PATH.")
    command = [lsar, "-j", "-e", "ISO-8859-1", "--", str(path)]
    listing = subprocess.run(command, capture_output=True, check=True, timeout=300)
    # lsar leaves control characters from odd member names unescaped.
    archive = json.loads(listing.stdout.decode("utf-8", errors="replace"), strict=False)
    flags = {}
    for entry in archive["lsarContents"]:
        if entry.get("XADIsDirectory"):
            continue
        mask, origin = None, "none"
        if "XADAmigaProtectionBits" in entry:
            mask, origin = entry["XADAmigaProtectionBits"], "amiga"
        elif entry.get("LHAOS") == AMIGA_OS and "XADDOSFileAttributes" in entry:
            mask, origin = entry["XADDOSFileAttributes"], "amiga-lha-os"
        elif "XADPosixPermissions" in entry:
            origin = "posix"
        flags[entry["XADFileName"].lower()] = {
            "mask": mask, "comment": entry.get("XADComment"), "origin": origin,
        }
    return flags


def adf_flags(path):
    device = BlkDevFactory().open(str(path), read_only=True)
    try:
        volume = ADFSVolume(device)
        volume.open()
        flags = {}
        for name, node in walk(volume.get_root_dir()):
            if node.is_file():
                info = node.get_meta_info()
                flags[name.lower()] = {
                    "mask": info.get_protect(),
                    "comment": info.get_comment_unicode_str() or None,
                    "origin": "amiga",
                }
        return flags
    finally:
        device.close()


def member_flags(flags, source):
    if source.lower() in flags:
        return flags[source.lower()]
    wanted = windows_name(relative_path(source))
    matches = [
        value for name, value in flags.items()
        if windows_name(relative_path(name)) == wanted
    ]
    return matches[0] if len(matches) == 1 else None


def decide(package_data, archive_dir, *, cache=None):
    """Decide the protection and comment of every file in a package manifest."""
    cache = {} if cache is None else cache
    pins = package_data["archives"] | package_data.get("nestedArchives", {})
    nested = package_data.get("nestedArchives", {})
    decisions = []
    with TemporaryDirectory() as folder:
        scratch = Path(folder)
        extracted = unpack_archives(package_data, archive_dir, scratch)

        def listing(name):
            pin = pins[name]
            key = (pin["sha256"], pin.get("payloadOffset"), pin.get("extractor") == "amiga-adf")
            if key not in cache:
                if name in nested:
                    path = extracted[pin["archive"]] / relative_path(pin["source"])
                else:
                    path = archive_dir / name
                if pin.get("extractor") == "amiga-adf":
                    cache[key] = adf_flags(path)
                else:
                    cache[key] = archive_flags(path, payload_offset=pin.get("payloadOffset"))
            return cache[key]

        for entry, content in verified_sources(package_data, archive_dir, scratch, extracted=extracted):
            current = {"protection": entry["protection"], "comment": entry["comment"]}
            reason = protection_reason(entry)
            if reason:
                decisions.append(Decision(
                    entry["path"], current, entry["protection"], entry["comment"], "exception", reason,
                ))
                continue
            member = None
            details = []
            if entry.get("archive"):
                member = member_flags(listing(entry["archive"]), entry["source"])
                if member is None:
                    details.append("member not listed")
            comment = (member or {}).get("comment") or ""
            if not usable_comment(comment):
                details.append(f"unusable comment: {comment!r}")
                comment = ""
            if member and member["mask"] is not None:
                mask, source = member["mask"] & 0xFF & ~ARCHIVED, "archive"
            else:
                mask, source = 0 if content.startswith(HUNK_HEADER) else 2, "rule"
                if member:
                    details.append(f"{member['origin']} flags only")
            decisions.append(Decision(entry["path"], current, mask, comment, source, "; ".join(details)))
    return decisions


def manifest_paths(packages):
    return [REPO / "packages" / f"{name}.json" for name in packages] if packages else sorted(
        (REPO / "packages").glob("*.json")
    )


def catalogue_decisions(archive_dir, packages=None):
    cache = {}
    return {
        path.stem: decide(load_package(path.stem), archive_dir, cache=cache)
        for path in manifest_paths(packages)
    }


def differs(decision):
    return decision.current != {"protection": decision.decided, "comment": decision.comment}


def summary(decisions):
    counts = Counter()
    for decision in decisions:
        counts[decision.source] += 1
        if decision.current["protection"] != decision.decided:
            counts[f"{decision.current['protection']:#04x}->{decision.decided:#04x}"] += 1
        if decision.current["comment"] != decision.comment:
            counts["comment changes"] += 1
    return counts


def apply_entry(text, values):
    """Write new values into one file entry without reformatting it."""
    for key in ("protection", "comment"):
        value = json.dumps(values[key], ensure_ascii=False)
        text, count = re.subn(
            rf'("{key}":\s*)(?:\d+|{STRING})', lambda match: match[1] + value, text,
        )
        if count != 1:
            raise ValueError(f"Expected one {key} field: {text}")
    if "protectionReason" in values and '"protectionReason"' not in text:
        comment = re.search(rf'(\s*)"comment":\s*{STRING}', text)
        reason = json.dumps(values["protectionReason"], ensure_ascii=False)
        separator = comment[1] if "\n" in comment[1] else " "
        text = f'{text[:comment.end()]},{separator}"protectionReason": {reason}{text[comment.end():]}'
    return text


def apply_manifest(path, decisions, *, keep_runnable=False):
    """Write the decisions into a manifest and return how many file entries changed."""
    text = path.read_bytes().decode("utf-8")
    data = json.loads(text)
    decided = {decision.path: decision for decision in decisions}
    updates = {}
    for entry in data["files"]:
        decision = decided[entry["path"]]
        if decision.source == "exception":
            continue
        values = {"protection": decision.decided, "comment": decision.comment}
        if keep_runnable and decision.decided & NOT_RUNNABLE and not entry["protection"] & NOT_RUNNABLE:
            values.update(protection=entry["protection"], protectionReason=KEPT_RUNNABLE)
        if any(entry.get(key) != value for key, value in values.items()):
            entry.update(values)
            updates[entry["path"]] = values

    def rewrite(match):
        if match[1] is None:
            return match[0]
        entry = json.loads(match[1])
        values = updates.get(entry.get("path")) if "sha256" in entry else None
        return apply_entry(match[0], values) if values else match[0]

    if updates:
        text = FLAT_OBJECT.sub(rewrite, text)
        if json.loads(text) != data:
            raise ValueError(f"Cannot rewrite the file entries of {path}")
        path.write_bytes(text.encode("utf-8"))
    return len(updates)


def apply(args):
    results = catalogue_decisions(args.archives.resolve(), args.package)
    changed = sum(
        apply_manifest(REPO / "packages" / f"{package}.json", decisions, keep_runnable=args.keep_runnable)
        for package, decisions in results.items()
    )
    print(f"Updated {changed} file entries.")
    return 0


def check(args):
    results = catalogue_decisions(args.archives.resolve(), args.package)
    drift = [
        f"{package}: {decision.path}: {decision.current} differs from the decision "
        f"{{'protection': {decision.decided}, 'comment': {decision.comment!r}}} ({decision.source})"
        for package, decisions in results.items() for decision in decisions if differs(decision)
    ]
    if drift:
        print("\n".join(drift), file=sys.stderr)
        return 1
    print(f"The protection and comments of {len(results)} manifests match the decisions.")
    return 0


def expected_disk(installed, output):
    """Copy an installed disk and give every catalogue file its protection and comment."""
    with installed.open("rb") as source, output.open("xb") as target:
        shutil.copyfileobj(source, target)
    entries = [
        entry for path in manifest_paths(None) for entry in load_package(path.stem)["files"]
    ]
    device = BlkDevFactory().open(str(output), read_only=False)
    try:
        volume = ADFSVolume(device)
        volume.open()
        for entry in entries:
            node = volume.get_path_name(FSString(entry["path"]), allow_dir=False)
            if node is None:
                raise ValueError(f"Missing from the installed disk: {entry['path']}")
            node.change_protect(entry["protection"])
            if entry["comment"]:
                node.change_comment(FSString(entry["comment"]))
            elif node.get_meta_info().get_comment_unicode_str():
                raise ValueError(f"Cannot clear the installed comment: {entry['path']}")
        volume.close()
    finally:
        device.close()
    return len(entries)


def write_expected_disk(args):
    count = expected_disk(args.installed, args.output)
    print(f"Set the protection and comments of {count} files on {args.output}.")
    return 0


def report(args):
    results = catalogue_decisions(args.archives.resolve(), args.package)
    total = Counter()
    for package, decisions in results.items():
        counts = summary(decisions)
        total.update(counts)
        print(f"{package}: {', '.join(f'{key} {value}' for key, value in sorted(counts.items()))}")
        for decision in decisions:
            if differs(decision) or "comment" in decision.detail or "not listed" in decision.detail:
                note = f" comment {decision.comment!r}" if decision.comment else ""
                detail = f" [{decision.detail}]" if decision.detail else ""
                print(f"  {decision.path}: {decision.current['protection']:#04x} -> {decision.decided:#04x} "
                      f"({decision.source}){note}{detail}")
    print("\nTotal:")
    for key, value in sorted(total.items()):
        print(f"  {key}: {value}")
    unusual = [
        (package, decision) for package, decisions in results.items() for decision in decisions
        if decision.decided not in COMMON_MASKS
    ]
    print(f"\nUnusual masks to review: {len(unusual)}")
    for package, decision in unusual:
        print(f"  {decision.decided:#04x} {decision.path} ({package}, {decision.source})")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(
            {"summary": total, "packages": {
                package: [asdict(decision) for decision in decisions] for package, decisions in results.items()
            }}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    report_args = commands.add_parser("report", help="show each decision that differs from the manifests")
    report_args.add_argument("--archives", type=Path, required=True)
    report_args.add_argument("--package", nargs="+", metavar="ID")
    report_args.add_argument("--json", type=Path)
    apply_args = commands.add_parser("apply", help="write the decisions into the manifests")
    apply_args.add_argument(
        "--keep-runnable", action="store_true",
        help="keep currently runnable files runnable and record why",
    )
    check_args = commands.add_parser("check", help="fail if a manifest differs from the decisions")
    for command in (apply_args, check_args):
        command.add_argument("--archives", type=Path, required=True)
        command.add_argument("--package", nargs="+", metavar="ID")
    disk_args = commands.add_parser("expected-disk", help="set the manifest values on a copy of a disk")
    disk_args.add_argument("--installed", type=Path, required=True, help="closed installed hardfile, only read")
    disk_args.add_argument("--output", type=Path, required=True, help="new hardfile")
    args = parser.parse_args()
    actions = {"report": report, "apply": apply, "check": check, "expected-disk": write_expected_disk}
    try:
        return actions[args.command](args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
