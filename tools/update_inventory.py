"""Export the managed part of a verified BCWB installation for release comparisons."""

import argparse
import json
from pathlib import Path
import re
from zipfile import BadZipFile

import distribution as dist
from package import digest, relative_path
from release_gate import sha256
from updater_payload import INSTALL_MARKER, PROTECTION, TLS_DIR, VERSION_FILE, validate_version


RESERVED = (
    "s/bcwb-version", "system/bcwbupdate.state", "temp/bcwbupdate",
    "temp/bcwbupdate.log", "backups/bcwbupdate", "backups/bcwbupdate-new",
    "backups/bcwbupdate-old",
)
DEFICONS = "Prefs/Env-Archive/deficons.prefs"
# Reviewed input and output of BCWB-UpdateDefIcons.rexx on AmigaOS 3.2.2.1.
# A changed rule set or OS input must be verified before updating this pair.
DEFICONS_ORIGINAL = "3ce79c999844ec6de265c97e050399753a82a2deb70d142e1c12b07e7d8fddba"
DEFICONS_INSTALLED = "8466d8f39419d70a8833d4719570ca318d56de06197558614278d79a75df7087"


def validate_path(path):
    if not isinstance(path, str) or len(path) >= 512 or re.search(r"[\x00-\x1f\x7f-\x9f?]|[^\x00-\xff]", path):
        raise ValueError(f"Invalid Amiga path: {path!r}")
    parts = relative_path(path).parts
    if any(len(part) > 107 for part in parts):
        raise ValueError(f"Amiga path component too long: {path}")
    key = path.lower()
    for reserved in RESERVED:
        if key == reserved or key.startswith((reserved + "/", reserved + ".")):
            raise ValueError(f"Reserved updater path: {path}")
    return path


def validate_entry(entry):
    if not isinstance(entry, dict) or entry.get("type") not in ("file", "directory"):
        raise ValueError("Invalid inventory entry type.")
    path = validate_path(entry.get("path"))
    expected = {"path", "type", "protection", "comment"}
    protection, comment = entry.get("protection"), entry.get("comment")
    if type(protection) is not int or not 0 <= protection <= 0xffff:
        raise ValueError(f"Invalid protection mask: {path}")
    if not isinstance(comment, str) or len(comment) > 79 or "\0" in comment or not all(ord(c) <= 255 for c in comment):
        raise ValueError(f"Invalid Amiga comment: {path}")
    if entry["type"] == "file":
        if any(reserved.startswith(path.lower() + "/") for reserved in RESERVED):
            raise ValueError(f"Updater parent must remain a drawer: {path}")
        expected.update(("bytes", "sha256"))
        size, checksum = entry.get("bytes"), entry.get("sha256")
        if type(size) is not int or not 0 <= size <= 0x7fffffff:
            raise ValueError(f"Invalid file size: {path}")
        if not isinstance(checksum, str) or not re.fullmatch("[0-9a-f]{64}", checksum):
            raise ValueError(f"Invalid SHA-256: {path}")
    if entry.keys() != expected:
        raise ValueError(f"Unexpected inventory fields: {path}")
    return entry


def validate_inventory(document):
    if (not isinstance(document, dict) or document.keys() != {"schema", "version", "entries"}
            or type(document["schema"]) is not int or document["schema"] != 1
            or not isinstance(document["entries"], list)):
        raise ValueError("Expected a schema 1 inventory.")
    validate_version(document["version"])
    entries = {}
    for entry in document["entries"]:
        validate_entry(entry)
        key = entry["path"].lower()
        if key in entries:
            raise ValueError(f"Duplicate managed path: {entry['path']}")
        entries[key] = entry
    for path in entries:
        for parent in relative_path(path).parents:
            if str(parent) in entries and entries[str(parent)]["type"] != "directory":
                raise ValueError(f"File used as a parent drawer: {parent}")
    return entries


def verify_ledger(ledger, archive):
    if ledger.get("development") is not True:
        raise ValueError("Use a current build ledger.")
    with dist.open_shipment(archive) as shipment:
        files = dist.layout_files(shipment)
        drawers = sorted(item.filename for item in shipment.infolist() if item.is_dir())
        if files.keys() != ledger["files"].keys() or drawers != sorted(ledger["directories"]):
            raise ValueError("The ledger and verified ZIP name different entries.")
        for path, member in files.items():
            source = ledger["files"][path]
            if digest(shipment.read(member)) != source["sha256"]:
                raise ValueError(f"Ledger checksum differs from the verified ZIP: {path}")
            if path.startswith(dist.PAYLOAD):
                installed = path.removeprefix(dist.PAYLOAD)
                if installed == INSTALL_MARKER:
                    installed = VERSION_FILE
                elif installed == VERSION_FILE:
                    raise ValueError("The live version must be committed at the end of installation.")
                kind = "updater" if installed in PROTECTION else "package"
                if source["kind"] != kind or source["installedPath"].lower() != installed.lower():
                    raise ValueError(f"Unowned or misdirected payload: {path}")


def release_payload(archive, entries, destination):
    """Stage only distributable files for an update, never bytes from an installed disk."""
    root = Path(destination)
    root.mkdir(exist_ok=True)
    if root.is_symlink() or any(root.iterdir()):
        raise ValueError("Use an empty staging directory.")
    with dist.open_shipment(archive) as shipment:
        files = dist.layout_files(shipment)
        members = dist.payload_members(files, dist.amiga_name)
        members.update({path.lower(): member for path, member in dist.RELEASE_HELP.items()})
        for entry in entries:
            path = validate_path(entry["path"])
            member = members.get(path.lower())
            if member not in files:
                raise ValueError(f"No distributable ZIP source for {path}. Review the installer change.")
            if files[member].file_size != entry["bytes"]:
                raise ValueError(f"Release ZIP file size differs: {path}")
            data = shipment.read(files[member])
            if digest(data) != entry["sha256"]:
                raise ValueError(f"Release ZIP checksum differs: {path}")
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(data)


def managed_inventory(version, clean_label, clean, label, installed, ledger):
    """Reconcile the catalogue and installer effects before exporting an allowlist."""
    validate_version(version)
    trace = dist.trace_installed(clean, installed, ledger)
    changes = trace["installedChanges"]
    if "version" in ledger or PROTECTION.keys() & installed.keys():
        if ledger.get("version") != version or installed.get(VERSION_FILE, {}).get("sha256") != digest(
                (version + "\n").encode("ascii")):
            raise ValueError("The installed version differs from the release ledger.")
        for path, mask in PROTECTION.items():
            if (changes.get(path, {}).get("kind") != "updater"
                    or installed[path]["protection"] != mask or installed[path]["comment"]):
                raise ValueError(f"Unverified updater file or metadata: {path}")
        if (dist.PAYLOAD + TLS_DIR + "/" not in ledger["directories"]
                or installed.get(TLS_DIR) != {"type": "directory", "protection": 0, "comment": ""}):
            raise ValueError("Unverified updater TLS drawer.")
        changes[TLS_DIR] = {"kind": "updater"}
    if (clean[DEFICONS]["sha256"] != DEFICONS_ORIGINAL
            or installed[DEFICONS]["sha256"] != DEFICONS_INSTALLED
            or any(clean[DEFICONS][field] != installed[DEFICONS][field] for field in ("protection", "comment"))
            or changes["Rexxc/BCWB-UpdateDefIcons.rexx"]["kind"] != "package"):
        raise ValueError("Review the generated DefIcons preferences and their source before release.")
    changes[DEFICONS] = {"kind": "installer_generated"}
    _, removed = dist.installer_operations(clean_label, clean, label, installed, trace, asset_kind="installer_assets")
    ownership = dist.verify_ownership(installed, trace, removed, spelling=dist.amiga_name)
    if ownership["unexplainedPaths"] or ownership["ownershipOverlaps"]:
        raise ValueError(f"Unresolved installation ownership: {ownership}")
    managed = changes.keys() | set(ownership["unchangedCataloguePaths"])
    managed.discard(VERSION_FILE)
    entries = [{"path": path, **installed[path]} for path in sorted(managed, key=str.lower)]
    document = {"schema": 1, "version": version, "entries": entries}
    validate_inventory(document)
    return document


def export_inventory(version, clean, installed, ledger, verification, archive):
    report = json.loads(verification.read_text(encoding="utf-8"))
    if (report.get("status") != "matched" or report.get("zipSha256") != sha256(archive)
            or sha256(installed) not in (report.get("installedSha256"), report.get("referenceSha256"))
            or report.get("differences") != {"added": [], "removed": [], "changed": []}):
        raise ValueError("Supply the exact ZIP and closed installation from a passing release check.")
    sources = json.loads(ledger.read_text(encoding="utf-8"))
    verify_ledger(sources, archive)
    label, actual = dist.disk_inventory(installed)
    if label != report["installedVolume"] or len(actual) != report["installedEntries"]:
        raise ValueError("The installed filesystem differs from the release report.")
    return managed_inventory(version, *dist.disk_inventory(clean), label, actual, sources)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    for name in ("clean", "installed", "ledger", "verification", "zip", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        inventory = export_inventory(args.version, args.clean, args.installed, args.ledger, args.verification, args.zip)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="ascii", newline="\n") as output:
            json.dump(inventory, output, indent=2)
            output.write("\n")
        print(f"Verified {len(inventory['entries'])} managed entries for {args.version}.")
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
