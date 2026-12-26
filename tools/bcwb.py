"""Check, prepare, verify, and apply local BestClassicWB package updates."""

import argparse
from copy import deepcopy
from hashlib import file_digest
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from amiga_metadata import decide
from apply_update import clean_checkout, promote
from candidate_update import build_overlay, verify_install
from package import (
    REPO, archive_members, extract_archive, load_manifest, load_package, relative_path, require_exact_member,
)
from prepare_update import candidate_proposal, compare, installed_inventory
import update_report


DEFAULTS = {
    "reference": "tmp/baseline/post-parity-icon-followup/test.hdf",
    "stockZip": "tmp/baseline/BestClassicWB-v2.1.12.zip",
    "archiveCache": "tmp/baseline/distribution-archives",
    "runs": "tmp/updates",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def local_paths():
    config = REPO / "tmp/updater/config.json"
    values = read_json(config) if config.is_file() else {}
    if not isinstance(values, dict) or values.keys() - DEFAULTS.keys():
        raise ValueError(f"Unknown settings in {config}. Supported keys: {', '.join(DEFAULTS)}")
    if any(not isinstance(value, str) or not value.strip() for value in values.values()):
        raise ValueError(f"Expected nonempty path strings in {config}.")
    return {key: (REPO / value).resolve() for key, value in (DEFAULTS | values).items()}


def identifier(value, label):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._+-]{0,79}", value) or value.endswith("."):
        raise ValueError(f"Invalid {label}: {value}")
    # Windows device names are reserved even when they have an extension.
    stem = value.split(".")[0].upper()
    if stem in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(?:COM|LPT)[0-9]", stem):
        raise ValueError(f"Invalid {label}: {value}")
    return value


def discover(package):
    try:
        report = update_report.discover_update(package, None)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"status": "check_failed", "detail": str(error)}
    if report["status"] == "pinned_archive_check_only":
        report["status"] = "unconfigured"
    return report


def check_updates(args):
    catalogue = update_report.catalogue()
    report = {}
    for package in (args.packages + args.package) or catalogue:
        if package not in catalogue:
            raise ValueError(f"Unknown package ID: {package}")
        report[package] = {"installedVersion": catalogue[package]["version"], **discover(catalogue[package])}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for package, result in report.items():
            observed = " -> " + result["observedVersion"] if result.get("observedVersion") else ""
            detail = " (" + result["detail"] + ")" if result.get("detail") else ""
            print(f"{package}: {result['installedVersion']}{observed} [{result['status']}]{detail}")
            if advisory := result.get("releaseAdvisory"):
                print(f"  Release advisory: {advisory['observedVersion']} ({advisory['url']})")
            if result["status"] == "manual_review":
                print(f"  Review source: {result['source']}")
            if result["status"] != "held_update":
                for hold in result.get("heldMembers", []):
                    print(f"  Held member: {hold['path']} ({hold['reason']})")
            if review := result.get("manualReview"):
                print(f"  Manual review: {review['reason']} ({review['url']})")
    return int(any(result["status"] == "check_failed" for result in report.values()))


def available_update(baseline, version):
    report = discover(baseline)
    if report["status"] != "newer_release":
        detail = report.get("detail", report["status"])
        raise ValueError(f"No automatically selectable newer release: {detail}. Supply a reviewed manifest if available.")
    observed = report["observedVersion"].removeprefix("v")
    if version is not None and version.removeprefix("v") != observed:
        raise ValueError(f"The configured source reports {observed}. Supply a reviewed manifest for {version}.")
    return observed, report["candidate"]


def automatic_manifest(baseline, version, asset, archives, scratch):
    candidate = deepcopy(baseline)
    pins = candidate["archives"]
    members = [entry for entry in candidate["files"] if entry.get("archive")]
    if len(pins) != 1 or candidate.get("nestedArchives") or not members:
        raise ValueError("This package needs a reviewed candidate manifest (--manifest).")
    old_name, pin = next(iter(pins.items()))
    if (pin.keys() - {"url", "sha256", "extractor", "publisherDigest"}
            or pin.get("extractor", "tar") not in {"7zip", "tar"}
            or any(entry.get("sourceTransform") or entry["archive"] != old_name for entry in members)):
        raise ValueError("This package needs a reviewed candidate manifest (--manifest).")
    name = identifier(asset["filename"], "archive filename")
    data = update_report.content(asset["url"])
    digest = update_report.checksum(data)
    if asset["publisherDigest"] is not None and asset["publisherDigest"] != "sha256:" + digest:
        raise ValueError(f"Publisher digest mismatch: {name}")
    update_report.save_archive(archives, name, data, digest)
    new_pin = pin | {"url": asset["url"], "sha256": digest, "publisherDigest": asset["publisherDigest"]}
    listed = archive_members(archives / name, pin.get("extractor", "tar"))
    for entry in members:
        require_exact_member(listed, entry["source"])
    extracted = extract_archive(archives / name, scratch / "members", new_pin)
    for entry in members:
        path = extracted / relative_path(entry["source"])
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(extracted):
            raise ValueError(f"Expected an archive file at {entry['source']}. Supply a reviewed mapping.")
        entry.update(archive=name, sha256=sha256(path))
    candidate.update(version=version, archives={name: new_pin})
    decisions = {decision.path: decision for decision in decide(candidate | {"files": members}, archives)}
    for entry in members:
        decision = decisions[entry["path"]]
        entry.update(protection=decision.decided, comment=decision.comment)
    return candidate


def write_review(path, baseline, candidate, proposal):
    lines = [
        f"# {proposal['package']} {proposal['baselineVersion']} → {proposal['candidateVersion']}",
        "", f"Status: {proposal['status']}", "", "## Candidate archives", "",
    ]
    for name, archive in candidate["archives"].items():
        origin = "Publisher SHA-256 verified" if archive.get("publisherDigest") else "Locally pinned SHA-256"
        lines.append(f"- {name} from {archive['url']}. {origin} {archive['sha256']}.")
    lines.extend(["", "## Installed changes", ""])
    old_files = {entry["path"]: entry for entry in baseline["files"]}
    new_files = {entry["path"]: entry for entry in candidate["files"]}
    for kind, changes in proposal["changes"].items():
        for change in changes:
            before = change.get("before", change if kind == "removed" else {})
            after = change.get("after", change if kind == "added" else {})
            old, new = old_files.get(before.get("path"), {}), new_files.get(after.get("path"), {})
            description = f"- {kind.title()} {(after or before)['path']}"
            if old.get("source") or new.get("source"):
                description += f" ({old.get('source', '—')} → {new.get('source', '—')})"
            if kind == "changed":
                description += f". Fields: {', '.join(change['fields'])}"
            lines.append(description + ".")
    counts = proposal["counts"]
    lines.append(f"\n{counts['unchanged']} installed package entries match the reference.")
    for key in ("ownershipConflicts", "guardedChanges", "dependencyChecks", "dependencyChanges",
                "changedCheckedBCWBInputs", "affectedStockInstallerPaths", "candidateNotes"):
        value = proposal.get(key)
        if value and (key != "dependencyChanges" or any(value.values())):
            lines.extend(["", f"## {key}", "", "~~~json", json.dumps(value, indent=2), "~~~"])
    lines.extend(["", "See proposal.json for exact hashes, protection bits, and comments."])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def prepare_update(args, settings):
    package = identifier(args.package, "package ID")
    baseline = load_package(package)
    base_commit, _ = clean_checkout()
    reference = (args.reference or settings["reference"]).resolve(strict=True)
    if bool(args.manifest) != bool(args.candidate_archives):
        raise ValueError("Supply --manifest and --candidate-archives together.")
    manual = load_manifest(args.manifest) if args.manifest else None
    version, asset = (manual["version"], None) if manual else available_update(baseline, args.version)
    identifier(version, "candidate version")
    run = (args.output or settings["runs"] / package / version).resolve()
    if run.exists():
        raise ValueError(f"Proposal directory already exists: {run}")
    run.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".prepare-", dir=run.parent) as temp:
        scratch = Path(temp)
        staged = scratch / "run"
        archives = staged / "archives"
        archives.mkdir(parents=True)
        if manual:
            for name in manual["archives"]:
                identifier(name, "archive filename")
                shutil.copyfile(args.candidate_archives / name, archives / name)
            candidate = manual
        else:
            candidate = automatic_manifest(baseline, version, asset, archives, scratch)
        proposal, _, _ = candidate_proposal(package, candidate, archives, reference)
        write_json(staged / "candidate.json", candidate)
        write_json(staged / "proposal.json", proposal)
        write_review(staged / "review.md", baseline, candidate, proposal)
        if proposal["status"] == "ready_for_review":
            build_overlay(candidate, proposal, archives, staged / "candidate.hdf")
        if clean_checkout()[0] != base_commit:
            raise ValueError("Checkout changed during preparation.")
        write_json(staged / "run.json", {
            "package": package, "version": version, "baseCommit": base_commit,
            "reference": str(reference), "candidateSha256": sha256(staged / "candidate.json"),
            "proposalSha256": sha256(staged / "proposal.json"),
        })
        staged.rename(run)
    print(f"{package} {version}: {proposal['status']}. Review: {run / 'review.md'}")
    if proposal["status"] != "ready_for_review":
        return 1
    print(f"Apply {run / 'candidate.hdf'} in WinUAE to a copy of the reference disk.")
    print(f"Close WinUAE and save that disk and smoke notes as {run / 'installed.hdf'} and {run / 'runtime.md'}.")
    return 0


def find_run(args, settings):
    if args.run:
        return args.run.resolve(strict=True)
    package, separator, version = args.package.partition("@")
    root = settings["runs"] / identifier(package, "package ID")
    if separator:
        return (root / identifier(version, "candidate version")).resolve(strict=True)
    matches = sorted(root.glob("*/run.json"))
    if not matches:
        raise ValueError(f"No prepared proposal for {package}. Run prepare first.")
    if len(matches) != 1:
        choices = ", ".join(f"{package}@{path.parent.name}" for path in matches)
        raise ValueError(f"Select the exact proposal: {choices}")
    return matches[0].parent


def reviewed_run(args, settings):
    run = find_run(args, settings)
    record = read_json(run / "run.json")
    package = identifier(record["package"], "package ID")
    selected, separator, version = args.package.partition("@")
    if selected != package or (separator and version != record["version"]):
        raise ValueError("The staged run belongs to a different package or version.")
    commit, _ = clean_checkout()
    if commit != record["baseCommit"]:
        raise ValueError("Checkout commit differs from the proposal. Prepare again from this commit.")
    if any(sha256(run / file) != record[key]
           for file, key in (("candidate.json", "candidateSha256"), ("proposal.json", "proposalSha256"))):
        raise ValueError("The staged manifest or proposal changed. Prepare it again.")
    candidate = load_manifest(run / "candidate.json")
    if candidate["version"] != record["version"]:
        raise ValueError("The staged candidate version differs from the prepared run.")
    reference = Path(record["reference"])
    reviewed = read_json(run / "proposal.json")
    if sha256(reference) != reviewed["stockImage"]["sha256"]:
        raise ValueError("The reference hardfile SHA-256 differs from the reviewed proposal.")
    proposal, before, expected = candidate_proposal(package, candidate, run / "archives", reference)
    if proposal != reviewed or proposal["status"] != "ready_for_review":
        raise ValueError("The staged inputs do not reproduce a ready proposal.")
    return run, record, candidate, proposal, before, expected


def verify_update(args, settings):
    run, record, _, proposal, before, expected = reviewed_run(args, settings)
    installed = (args.installed or run / "installed.hdf").resolve(strict=True)
    runtime = (args.runtime or run / "runtime.md").resolve(strict=True)
    if installed.samefile(record["reference"]):
        raise ValueError("Verify a separate, closed WinUAE test disk.")
    if not runtime.read_text(encoding="utf-8-sig").strip():
        raise ValueError("Record the WinUAE smoke test before verifying.")
    installed_hash, runtime_hash = sha256(installed), sha256(runtime)
    with TemporaryDirectory(prefix=".verify-", dir=run) as temp:
        output = Path(temp) / "inventory.json"
        failed = False
        try:
            verify_install(proposal, record["proposalSha256"], before, expected, installed, output)
        except ValueError:
            if not output.is_file():
                raise
            failed = True
        if sha256(installed) != installed_hash or sha256(runtime) != runtime_hash:
            raise ValueError("The test disk or runtime notes changed during verification.")
        report = read_json(output) | {
            "installed": str(installed), "installedSha256": installed_hash,
            "runtime": str(runtime), "runtimeSha256": runtime_hash,
        }
        write_json(output, report)
        output.replace(run / "verification.json")
        if failed:
            raise ValueError(f"The installed disk differs from the proposal. See {run / 'verification.json'}.")
    print(f"Recorded WinUAE evidence: {run / 'verification.json'}")
    return 0


def apply_update(args, settings):
    run, record, candidate, proposal, _, expected = reviewed_run(args, settings)
    evidence = read_json(run / "verification.json")
    if (evidence["status"] != "matched" or evidence["proposalSha256"] != record["proposalSha256"]
            or evidence["stockImage"] != proposal["stockImage"]
            or sha256(Path(evidence["installed"])) != evidence["installedSha256"]
            or sha256(Path(evidence["runtime"])) != evidence["runtimeSha256"]):
        raise ValueError("The verification is stale or does not match the proposal. Verify again.")
    label, actual = installed_inventory(Path(evidence["installed"]))
    if label != proposal["stockImage"]["volume"] or any(compare(expected, actual).values()):
        raise ValueError("The verified disk no longer matches the complete proposal.")
    branch = args.branch or f"update/{record['package']}-{record['version']}"
    promote(record["package"], candidate, proposal, run, (args.stock_zip or settings["stockZip"]).resolve(),
            (args.archives or settings["archiveCache"]).resolve(), branch, args.issue,
            record["baseCommit"], evidence)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check the whole catalogue for updates by default")
    check.add_argument("packages", nargs="*", help="package IDs to check (default: all packages)")
    check.add_argument("--package", action="append", default=[], metavar="ID", help="check this package ID (repeatable)")
    check.add_argument("--json", action="store_true")
    prepare = commands.add_parser("prepare", help="make a candidate proposal and WinUAE transport")
    prepare.add_argument("package")
    source = prepare.add_mutually_exclusive_group()
    source.add_argument("--version")
    source.add_argument("--manifest", type=Path)
    prepare.add_argument("--candidate-archives", type=Path)
    prepare.add_argument("--reference", type=Path)
    prepare.add_argument("--output", type=Path)
    verify = commands.add_parser("verify", help="compare a closed test disk and save runtime evidence")
    apply = commands.add_parser("apply", help="build and apply a verified update on a new local branch")
    for command in (verify, apply):
        command.add_argument("package", help="package ID, or ID@VERSION when multiple proposals exist")
        command.add_argument("--run", type=Path, help="override the staged proposal directory")
    verify.add_argument("--installed", type=Path)
    verify.add_argument("--runtime", type=Path)
    apply.add_argument("--branch")
    apply.add_argument("--issue", required=True, help="reference to the reproduced issue")
    apply.add_argument("--stock-zip", type=Path)
    apply.add_argument("--archives", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "check":
            return check_updates(args)
        action = {"prepare": prepare_update, "verify": verify_update, "apply": apply_update}[args.command]
        return action(args, local_paths())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
