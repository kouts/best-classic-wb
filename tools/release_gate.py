"""Verify that release media and the installed filesystem match the WinUAE test."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from distribution import changes, disk_inventory


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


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
