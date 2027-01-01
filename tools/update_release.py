"""Build and verify a local BCWB release candidate for staging."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from amitools.fs.FSError import FSError

from distribution import disk_inventory
from package import REPO, digest
from prepare_update import compare
from release_gate import (check_disk_version, check_installer_versions, check_upgrade_disk, checked_media_report,
                          disk_entries, require_sha256, sha256)
from update_archives import (build_update, check_fields, check_notes, check_range, json_bytes, plan_update,
                             step_name, unique_keys, verify_archive)
from update_catalogue import catalogue_after, validate_catalogue
from update_inventory import export_inventory, release_payload, validate_inventory, validate_path, validate_version
from update_series import plain_notes


INVENTORY = "BCWB-Inventory.json"
CATALOGUE = "catalogue.json"
RECEIPT = "verified.json"
DEVELOPMENT_BASE = "2.4.0"


def read_document(path):
    if not path.is_file():
        raise ValueError(f"Expected a regular JSON file: {path}")
    data = path.read_bytes()
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_keys), digest(data)


def local_output(path):
    root = (REPO / "tmp").resolve()
    resolved = path.resolve()
    if path.is_symlink() or resolved == root or not resolved.is_relative_to(root):
        raise ValueError(f"Use a path inside the local tmp/ directory: {path}")
    return resolved


def previous_release(args):
    check_range(DEVELOPMENT_BASE, args.version)
    paths = (args.previous_inventory, args.previous_catalogue)
    pins = (args.previous_inventory_sha256, args.previous_catalogue_sha256)
    if args.baseline:
        if any(value is not None for value in (*paths, *pins)):
            raise ValueError("A baseline cannot have prior release inputs.")
        return "baseline", None, None, {"previousInventorySha256": None, "previousCatalogueSha256": None}
    if any(value is None for value in (*paths, *pins)):
        raise ValueError("Supply the previous inventory and catalogue with both exact SHA-256 pins, or use --baseline.")
    previous, inventory_hash = read_document(paths[0])
    catalogue, catalogue_hash = read_document(paths[1])
    if (inventory_hash != require_sha256(pins[0], "the previous inventory")
            or catalogue_hash != require_sha256(pins[1], "the previous catalogue")):
        raise ValueError("Previous release input differs from its SHA-256 pin.")
    validate_inventory(previous)
    validate_catalogue(catalogue)
    if previous["version"] != catalogue["latest"]:
        raise ValueError("Previous inventory version must match the catalogue's latest release.")
    check_range(DEVELOPMENT_BASE, catalogue["baseline"])
    check_range(catalogue["latest"], args.version)
    return "fresh" if args.fresh else "update", previous, catalogue, {
        "previousInventorySha256": inventory_hash, "previousCatalogueSha256": catalogue_hash,
    }


def tested_installation(args):
    for path in (args.zip, args.hdf, args.clean, args.installed, args.ledger):
        if not path.is_file():
            raise ValueError(f"Expected a regular release input: {path}")
    zip_report, zip_pin = read_document(args.zip_report)
    hdf_report, hdf_pin = read_document(args.hdf_report)
    checked_media_report(zip_report, "ZIP", args.zip)
    checked_media_report(hdf_report, "HDF", args.hdf)
    if any(zip_report[key] != hdf_report[key] for key in ("referenceSha256", "expectedVolume", "expectedEntries")):
        raise ValueError("Both passing media reports must refer to the same verified installation reference.")
    if args.clean.samefile(args.installed):
        raise ValueError("Use separate clean OS and verified installed hardfiles.")
    installed_hash = sha256(args.installed)
    if installed_hash not in (zip_report["installedSha256"], zip_report["referenceSha256"]):
        raise ValueError("The installed hardfile differs from the verified ZIP install and common reference.")
    check_installer_versions(args.zip, args.hdf, args.version)
    volume, entries = disk_inventory(args.installed)
    check_disk_version(disk_entries(entries), args.version, "Verified installed disk")
    if (volume, len(entries)) != (zip_report["expectedVolume"], zip_report["expectedEntries"]):
        raise ValueError("The installed filesystem differs from the passing reports.")
    ledger, ledger_hash = read_document(args.ledger)
    if not isinstance(ledger, dict) or ledger.get("version") != args.version:
        raise ValueError("The source ledger must match the target release version.")
    identities = {
        "zipSha256": zip_report["zipSha256"], "hdfSha256": hdf_report["hdfSha256"],
        "zipReportSha256": zip_pin, "hdfReportSha256": hdf_pin,
        "referenceSha256": zip_report["referenceSha256"], "installedSha256": installed_hash,
        "cleanSha256": sha256(args.clean), "ledgerSha256": ledger_hash,
    }
    target = export_inventory(args.version, args.clean, args.installed, args.ledger, args.zip_report, args.zip)
    return target, identities, volume


def review_diff(kind, previous, target, identities, assets, notes, manifest):
    return {
        "schema": 1, "kind": kind, "version": target["version"],
        "previous": previous["version"] if previous else None,
        "inputs": identities, "assets": assets, "notes": notes, "manifest": manifest,
        "changes": compare(validate_inventory(previous), validate_inventory(target)) if previous else None,
    }


def publish_candidate(stage, candidate, diff):
    """Publish new files without replacing another candidate or review diff."""
    diff.parent.mkdir(parents=True, exist_ok=True)
    candidate.mkdir()
    created = []
    try:
        for path in sorted(stage.iterdir()):
            destination = diff if path.name == "diff.json" else candidate / path.name
            os.link(path, destination)
            created.append(destination)
    except BaseException:
        for path in reversed(created):
            path.unlink()
        candidate.rmdir()
        raise


def build(args, candidate, diff):
    kind, previous, catalogue, prior = previous_release(args)
    if kind != "update" and (args.pre_install is not None or args.post_install is not None):
        raise ValueError("Install hooks require an ordinary update.")
    if candidate.exists() or diff.exists():
        raise ValueError("Choose a new candidate folder and review diff path.")
    notes = args.notes.read_text(encoding="utf-8") if args.notes else ""
    check_notes(notes)
    notes = plain_notes(notes)
    target, media, _ = tested_installation(args)
    candidate.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".bcwb-release-", dir=candidate.parent) as folder:
        stage = Path(folder)
        archive = None
        manifest = None
        if kind == "update":
            archive = stage / step_name(previous["version"], args.version)
            manifest = build_update(previous, target, args.zip, archive, notes=notes,
                                    pre_install=args.pre_install, post_install=args.post_install)
        next_catalogue = catalogue_after(catalogue, args.version, archive=archive, fresh=args.fresh, notes=notes)
        (stage / INVENTORY).write_bytes(json_bytes(target))
        (stage / CATALOGUE).write_bytes(json_bytes(next_catalogue))
        assets = asset_hashes(stage, archive)
        (stage / "diff.json").write_bytes(json_bytes(
            review_diff(kind, previous, target, media | prior, assets, notes, manifest)))
        publish_candidate(stage, candidate, diff)


def asset_hashes(candidate, archive):
    return {
        "inventorySha256": sha256(candidate / INVENTORY), "catalogueSha256": sha256(candidate / CATALOGUE),
        "updateSha256": sha256(archive) if archive is not None else None,
    }


def custom_expectations(path, version, covered):
    document, identity = read_document(path)
    check_fields(document, {"schema", "version", "entries"}, "customized expectations")
    if (type(document["schema"]) is not int or document["schema"] != 1 or document["version"] != version
            or not isinstance(document["entries"], list)):
        raise ValueError("Customized expectations must use schema 1 and the target version.")
    absent, present = {}, []
    for entry in document["entries"]:
        if isinstance(entry, dict) and entry.get("type") == "absent":
            check_fields(entry, {"path", "type"}, "absent path")
            name = validate_path(entry["path"]).lower()
            if name in absent:
                raise ValueError(f"Duplicate absent path: {name}")
            absent[name] = None
        else:
            present.append(entry)
    expected = validate_inventory(document | {"entries": present})
    if absent.keys() & expected.keys():
        raise ValueError("Customized expectations list a path as both present and absent.")
    expected.update(absent)
    missing = covered - expected.keys()
    if missing:
        raise ValueError(f"Customized expectations omit managed paths: {', '.join(sorted(missing))}.")
    return expected, identity


def runtime_evidence(path, label, update_hash, disk_hash, expected_hash, required):
    document, identity = read_document(path)
    check_fields(document, {"schema", "updateSha256", "installedSha256", "expectedSha256", "checks", "notes"},
                 f"{label} runtime evidence")
    if (type(document["schema"]) is not int or document["schema"] != 1
            or not isinstance(document["notes"], str) or not document["notes"].strip()):
        raise ValueError(f"Record nonempty runtime evidence for the {label} upgrade.")
    if (document["updateSha256"], document["installedSha256"], document["expectedSha256"]) != (
            update_hash, disk_hash, expected_hash):
        raise ValueError(f"{label} runtime evidence differs from the exact update, installed disk or expectations.")
    checks = document["checks"]
    if (not isinstance(checks, dict) or not required <= checks.keys()
            or any(passed is not True for passed in checks.values())):
        raise ValueError(f"{label} runtime evidence has a failed or missing check. Required: {', '.join(sorted(required))}.")
    return identity


def upgrade_evidence(args, previous, target, manifest, assets, volume):
    before = validate_inventory(previous)
    after = validate_inventory(target)
    covered = before.keys() | after.keys()
    clean = {key: after.get(key) for key in covered}
    custom, custom_hash = custom_expectations(args.custom_expected, args.version, covered)
    for disk in (args.clean_upgraded, args.custom_upgraded):
        if not disk.is_file() or disk.samefile(args.clean) or disk.samefile(args.installed):
            raise ValueError("Use separate closed hardfiles from the two upgrade scenarios.")
    if args.clean_upgraded.samefile(args.custom_upgraded):
        raise ValueError("Use separate closed hardfiles from the two upgrade scenarios.")
    check_upgrade_disk(args.clean_upgraded, args.version, clean, "Clean upgrade", volume=volume)
    check_upgrade_disk(args.custom_upgraded, args.version, custom, "Customized upgrade")
    clean_hash, upgraded_hash = sha256(args.clean_upgraded), sha256(args.custom_upgraded)
    clean_checks = {"coldBoot", "affectedSoftware"}
    custom_checks = {"coldBoot", "preservation", "backup", "retry"}
    if manifest["hooks"]:
        custom_checks.add("hooksRepeat")
    return {
        "cleanInstalledSha256": clean_hash, "customInstalledSha256": upgraded_hash,
        "customExpectedSha256": custom_hash,
        "cleanRuntimeSha256": runtime_evidence(args.clean_evidence, "Clean", assets["updateSha256"],
                                               clean_hash, assets["inventorySha256"], clean_checks),
        "customRuntimeSha256": runtime_evidence(args.custom_evidence, "Customized", assets["updateSha256"],
                                                upgraded_hash, custom_hash, custom_checks),
    }


def verify(args, candidate, diff):
    kind, previous, catalogue, prior = previous_release(args)
    scenario = (args.clean_upgraded, args.clean_evidence, args.custom_upgraded, args.custom_expected, args.custom_evidence)
    if kind == "update" and any(value is None for value in scenario):
        raise ValueError("An ordinary update requires both closed upgrade disks, customized expectations and runtime results.")
    if kind != "update" and any(value is not None for value in scenario):
        raise ValueError("Baseline and fresh releases have no incoming update to verify.")
    archive = candidate / step_name(previous["version"], args.version) if kind == "update" else None
    expected = {candidate / INVENTORY, candidate / CATALOGUE}
    if archive is not None:
        expected.add(archive)
    if (set(candidate.iterdir()) != expected
            or any(path.is_symlink() or not path.is_file() for path in expected)):
        raise ValueError("The unverified candidate folder must contain exactly the expected release files.")
    report, review_hash = read_document(diff)
    if not isinstance(report, dict):
        raise ValueError("Expected the private build diff.")
    notes = report.get("notes")
    check_notes(notes)
    inventory, inventory_hash = read_document(candidate / INVENTORY)
    next_catalogue, catalogue_hash = read_document(candidate / CATALOGUE)
    validate_inventory(inventory)
    validate_catalogue(next_catalogue)
    target, media, volume = tested_installation(args)
    if inventory != target:
        raise ValueError("Candidate inventory differs from the verified target installation.")
    manifest, update_hash = None, None
    if archive is not None:
        manifest = verify_archive(archive, required_kind="update")
        planned = plan_update(previous, target, notes=notes) | {"hooks": manifest["hooks"]}
        if manifest != planned:
            raise ValueError("Update manifest differs from the planned release operations.")
        files = [entry for entry in planned["operations"] if entry["type"] == "file" and entry["action"] != "remove"]
        with TemporaryDirectory(prefix=".bcwb-payload-", dir=candidate.parent) as folder:
            release_payload(args.zip, files, Path(folder))
        update_hash = sha256(archive)
    if next_catalogue != catalogue_after(catalogue, args.version, archive=archive, fresh=args.fresh, notes=notes):
        raise ValueError("Candidate catalogue differs from the planned release history or update archive.")
    assets = {"inventorySha256": inventory_hash, "catalogueSha256": catalogue_hash, "updateSha256": update_hash}
    if report != review_diff(kind, previous, target, media | prior, assets, notes, manifest):
        raise ValueError("Release inputs or candidate files differ from the private build diff.")
    evidence = {"buildDiffSha256": review_hash, **media}
    if archive is not None:
        evidence.update(upgrade_evidence(args, previous, target, manifest, assets, volume))
    receipt = {
        "schema": 1, "version": args.version, "kind": kind, "previous": report["previous"],
        "zipSha256": media["zipSha256"], "hdfSha256": media["hdfSha256"], **assets, **prior,
        "evidenceSha256": digest(json_bytes(evidence)),
    }
    with TemporaryDirectory(prefix=".bcwb-receipt-", dir=candidate.parent) as folder:
        staged = Path(folder) / RECEIPT
        staged.write_bytes(json_bytes(receipt))
        os.link(staged, candidate / RECEIPT)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("build", help="Build assets and a private review diff from passing installer tests.")
    check = commands.add_parser("verify", help="Check the candidate and approved runtime evidence before staging.")
    for command in (create, check):
        command.add_argument("--version", required=True)
        for name in ("zip", "zip-report", "hdf", "hdf-report", "clean", "installed", "ledger", "candidate", "diff"):
            command.add_argument("--" + name, type=Path, required=True)
        kind = command.add_mutually_exclusive_group()
        kind.add_argument("--baseline", action="store_true", help="First release with online update support.")
        kind.add_argument("--fresh", action="store_true", help="Successor that requires a fresh installation.")
        for name in ("previous-inventory", "previous-catalogue"):
            command.add_argument("--" + name, type=Path)
            command.add_argument("--" + name + "-sha256")
    for name in ("notes", "pre-install", "post-install"):
        create.add_argument("--" + name, type=Path)
    for name in ("clean-upgraded", "clean-evidence", "custom-upgraded", "custom-expected", "custom-evidence"):
        check.add_argument("--" + name, type=Path)
    args = parser.parse_args(argv)
    try:
        validate_version(args.version)
        candidate, diff = local_output(args.candidate), local_output(args.diff)
        if diff.is_relative_to(candidate) or candidate.is_relative_to(diff):
            raise ValueError("Keep the private review diff outside the candidate folder.")
        action = build if args.command == "build" else verify
        action(args, candidate, diff)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, BadZipFile, FSError,
            subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(candidate / RECEIPT if args.command == "verify" else candidate)


if __name__ == "__main__":
    main()
