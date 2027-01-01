"""Verify that release media and the installed filesystem match the WinUAE test."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from distribution import PAYLOAD, changes, disk_inventory, layout_files, open_shipment
from updater_payload import INSTALL_MARKER, VERSION_FILE


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require_sha256(value, label):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError(f"Expected a lowercase SHA-256 for {label}.")
    return value


def checked_media_report(report, asset, media):
    """Require a passing report for the exact release media bytes."""
    asset_key = f"{asset.lower()}Sha256"
    fields = {"status", asset_key, "referenceSha256", "installedSha256", "runtimeEvidenceSha256",
              "expectedVolume", "installedVolume", "expectedEntries", "installedEntries", "differences"}
    if (not isinstance(report, dict) or report.keys() != fields or report["status"] != "matched"
            or report["differences"] != {"added": [], "removed": [], "changed": []}
            or type(report["expectedEntries"]) is not int or report["expectedEntries"] < 1
            or type(report["installedEntries"]) is not int or report["expectedEntries"] != report["installedEntries"]
            or not isinstance(report["expectedVolume"], str) or not report["expectedVolume"]
            or report["expectedVolume"] != report["installedVolume"]):
        raise ValueError(f"A passing {asset} release report is required.")
    for key in (asset_key, "referenceSha256", "installedSha256", "runtimeEvidenceSha256"):
        require_sha256(report[key], f"{asset} report {key}")
    if sha256(media) != report[asset_key]:
        raise ValueError(f"The {asset} differs from its passing release report.")
    return report


def disk_entries(entries):
    by_name = {}
    for path, attributes in entries.items():
        key = path.lower()
        if key in by_name:
            raise ValueError(f"Duplicate Amiga path on disk: {path}")
        by_name[key] = {"path": path, **attributes}
    return by_name


def check_disk_version(entries, version, label, *, path=VERSION_FILE):
    data = (version + "\n").encode("ascii")
    entry = entries.get(path.lower(), {})
    if (entry.get("type") != "file" or entry.get("bytes") != len(data)
            or entry.get("sha256") != hashlib.sha256(data).hexdigest()):
        raise ValueError(f"{label} version file must contain {version} followed by LF.")


def check_installer_versions(zip_path, hdf_path, version):
    member = PAYLOAD + INSTALL_MARKER
    expected = (version + "\n").encode("ascii")
    with open_shipment(zip_path) as shipment:
        files = [entry for path, entry in layout_files(shipment).items() if path.lower() == member.lower()]
        if len(files) != 1 or files[0].file_size != len(expected) or shipment.read(files[0]) != expected:
            raise ValueError(f"ZIP installer version file must contain {version} followed by LF.")
    _, entries = disk_inventory(hdf_path)
    check_disk_version(disk_entries(entries), version, "HDF installer", path=member.removeprefix("src/"))


def check_upgrade_disk(hdf, version, expected, label, *, volume=None):
    """Match presence, exact spelling, contents and Amiga metadata for reviewed keys."""
    actual_volume, disk = disk_inventory(hdf)
    if volume is not None and actual_volume != volume:
        raise ValueError(f"{label} volume differs from the verified target: {actual_volume}.")
    entries = disk_entries(disk)
    check_disk_version(entries, version, label)
    for key, entry in expected.items():
        if entries.get(key) != entry:
            raise ValueError(f"{label} differs from reviewed expectations at {entry['path'] if entry else key}.")


def verify_release(candidate, tested, reference, installed, runtime_evidence, output, *, asset="ZIP"):
    asset_hash = sha256(candidate)
    if sha256(tested) != asset_hash:
        raise ValueError(f"The package-built {asset} differs from the {asset} tested in WinUAE.")
    if reference.samefile(installed):
        raise ValueError("Use separate expected and fresh WinUAE hardfiles.")
    if not runtime_evidence.read_text(encoding="utf-8").strip():
        raise ValueError("Record the WinUAE smoke results before release.")

    expected_label, expected = disk_inventory(reference)
    installed_label, actual = disk_inventory(installed)
    differences = changes(expected, actual)
    matched = expected_label == installed_label and not any(differences.values())
    report = {
        "status": "matched" if matched else "mismatch",
        f"{asset.lower()}Sha256": asset_hash,
        "referenceSha256": sha256(reference),
        "installedSha256": sha256(installed),
        "runtimeEvidenceSha256": sha256(runtime_evidence),
        "expectedVolume": expected_label,
        "installedVolume": installed_label,
        "expectedEntries": len(expected),
        "installedEntries": len(actual),
        "differences": differences,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    if not matched:
        raise ValueError(f"The fresh WinUAE install differs from the expected filesystem. See {output}.")
    print(f"Verified the tested {asset} and all {len(actual)} installed entries. See {output}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    candidate = parser.add_mutually_exclusive_group(required=True)
    candidate.add_argument("--zip", type=Path, help="ZIP just built from the package catalogue")
    candidate.add_argument("--hdf", type=Path, help="installer HDF just built from the package catalogue")
    tested = parser.add_mutually_exclusive_group(required=True)
    tested.add_argument("--tested-zip", type=Path, help="exact ZIP installed during WinUAE review")
    tested.add_argument("--tested-hdf", type=Path, help="exact installer HDF mounted during WinUAE review")
    parser.add_argument("--reference", type=Path, required=True, help="closed hardfile containing the expected install")
    parser.add_argument("--installed", type=Path, required=True, help="closed hardfile from the fresh install")
    parser.add_argument("--runtime-evidence", type=Path, required=True, help="reviewed WinUAE smoke results")
    parser.add_argument("--output", type=Path, required=True, help="new verification report path")
    args = parser.parse_args()
    if bool(args.hdf) != bool(args.tested_hdf):
        parser.error("Use --zip with --tested-zip or --hdf with --tested-hdf.")
    try:
        verify_release(args.hdf or args.zip, args.tested_hdf or args.tested_zip,
                       args.reference, args.installed, args.runtime_evidence, args.output,
                       asset="HDF" if args.hdf else "ZIP")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
