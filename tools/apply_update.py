"""Build and promote an approved replacement-only update."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from distribution import (
    PAYLOAD, RELEASE_ROOT, catalogue_drawers, catalogue_files, generated_blocks, payload_encodings,
    split_protection,
)
from package import REPO, digest, load_manifest, load_package, relative_path, verified_sources


def git(*args, repo=REPO, check=True, input=None):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], input=input, capture_output=True,
    )
    if check and result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"Git {args[0]} failed: {message}")
    return result


def clean_checkout():
    if git("status", "--porcelain", "--untracked-files=normal").stdout:
        raise ValueError("Start from a clean checkout before preparing or applying an update.")
    return (
        git("rev-parse", "HEAD").stdout.decode().strip(),
        git("symbolic-ref", "--short", "HEAD").stdout.decode("utf-8").strip(),
    )


def fresh_branch(branch):
    git("check-ref-format", "--branch", branch)
    if git("show-ref", "--verify", "--quiet", f"refs/heads/{branch}", check=False).returncode != 1:
        raise ValueError(f"Expected a new local branch: {branch}")


def replacement_paths(package, candidate, proposal):
    baseline = load_package(package)
    old = {entry["path"]: entry for entry in baseline["files"]}
    new = {entry["path"]: entry for entry in candidate["files"]}
    delta = proposal["changes"]
    if (delta["added"] or delta["removed"] or not delta["changed"]
            or baseline["directories"] != candidate["directories"] or old.keys() != new.keys()):
        raise ValueError("Apply requires an update that only replaces existing archive-backed files.")
    decided = {
        review["path"] for review in proposal.get("guardedChanges", []) if "decidedBy" in review
    }
    paths = {}
    for change in delta["changed"]:
        before, after = change["before"], change["after"]
        path = before["path"]
        allowed = {"bytes", "sha256"} | ({"protection", "comment"} if path in decided else set())
        if (set(change["fields"]) - allowed or "sha256" not in change["fields"]
                or after["type"] != "file" or path.lower().endswith(".info")
                or not old[path].get("archive") or not new[path].get("archive")):
            raise ValueError(f"Apply cannot promote this path or metadata change: {path}")
        paths[path] = after["sha256"]
    for path in old:
        if path not in paths and not old[path].get("archive") and old[path] != new[path]:
            raise ValueError(f"Apply cannot change a checked BCWB mapping: {path}")
    return paths


def combined_cache(destination, worktree, package, candidate, base_cache, staged_cache):
    destination.mkdir()
    pins = {}
    for manifest in sorted((worktree / "packages").glob("*.json")):
        data = candidate if manifest.stem == package else json.loads(manifest.read_text(encoding="utf-8"))
        for name, archive in data["archives"].items():
            if relative_path(name).name != name:
                raise ValueError(f"Expected a plain archive filename: {name}")
            key = name.casefold()
            source = (staged_cache if manifest.stem == package else base_cache) / name
            if key in pins and pins[key][0] != archive["sha256"]:
                raise ValueError(f"Catalogue pins different bytes under the same archive name: {name}")
            if key not in pins or manifest.stem == package:
                pins[key] = (archive["sha256"], source, name)
    for _, source, name in pins.values():
        shutil.copyfile(source, destination / name)


def build_distribution(worktree, stock_zip, cache, output):
    subprocess.run(
        [sys.executable, str(worktree / "tools/distribution.py"), "build", "--development",
         "--stock-zip", str(stock_zip), "--archives", str(cache), "--output", str(output)],
        cwd=worktree, check=True,
    )


def verify_protection_block(before, after, catalogue, drawers):
    old_outside, _ = split_protection(before)
    outside, blocks = split_protection(after)
    if outside != old_outside or blocks != generated_blocks(catalogue, drawers)[0]:
        raise ValueError("The installer differs beyond the protection commands of the candidate catalogue.")


def verify_zip_delta(baseline, candidate, expected, *, catalogue=None, drawers=()):
    def metadata(entry, encoding=None):
        host, attributes = encoding or (entry.create_system, entry.external_attr)
        return (entry.date_time, entry.compress_type, entry.comment, entry.extra,
                entry.internal_attr, attributes, host, entry.flag_bits)

    with ZipFile(baseline) as before, ZipFile(candidate) as after:
        if before.namelist() != after.namelist() or before.comment != after.comment:
            raise ValueError("Development ZIP layout or archive comment changed.")
        encodings = payload_encodings(after.namelist(), catalogue or [])
        changed = {}
        for old, new in zip(before.infolist(), after.infolist(), strict=True):
            # Attributes may change only to the encoding of the candidate's catalogue entry.
            if metadata(new) not in (metadata(old), metadata(old, encodings.get(new.filename))):
                raise ValueError(f"Development ZIP metadata changed: {old.filename}")
            old_bytes, new_bytes = before.read(old), after.read(new)
            if old_bytes == new_bytes:
                continue
            if new.filename == RELEASE_ROOT + "BCWB" and catalogue is not None:
                verify_protection_block(old_bytes, new_bytes, catalogue, drawers)
            else:
                changed[new.filename] = digest(new_bytes)
        if changed != expected:
            difference = sorted(name for name in changed.keys() | expected.keys()
                                if changed.get(name) != expected.get(name))
            raise ValueError(f"Development ZIP differs from the reviewed replacements: {difference}")


def build_patch(worktree, scratch, package, candidate, proposal, run, stock_zip, archive_cache, output):
    paths = replacement_paths(package, candidate, proposal)
    base_zip = scratch / "baseline.zip"
    build_distribution(worktree, stock_zip, archive_cache, base_zip)
    ledger = json.loads(base_zip.with_suffix(".sources.json").read_text(encoding="utf-8"))
    installed = {source["installedPath"]: member for member, source in ledger["files"].items()
                 if member.startswith(PAYLOAD) and source.get("package") == package}
    members = {path: installed[path] for path in paths}
    manifest_path = worktree / "packages" / f"{package}.json"
    manifest = candidate.copy()
    baseline = load_package(package)
    if "updates" in baseline or "updates" in candidate:
        updates = candidate.get("updates", baseline.get("updates")).copy()
        if updates.get("type") == "readme":
            current = baseline.get("updates", {}).get("comparisonVersion")
            if updates.get("comparisonVersion") in (None, current):
                updates["comparisonVersion"] = manifest["version"]
        manifest["updates"] = updates
    manifest.pop("intentionalChanges", None)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cache = scratch / "archives"
    combined_cache(cache, worktree, package, manifest, archive_cache, run / "archives")
    extracted = scratch / "extracted"
    extracted.mkdir()
    expected = {}
    for entry, content in verified_sources(candidate, run / "archives", extracted):
        if entry["path"] in paths:
            member = members[entry["path"]]
            target = worktree / member
            if not target.is_file() or target.is_symlink() or not target.resolve().is_relative_to(worktree):
                raise ValueError(f"Expected a tracked payload file for {entry['path']}: {member}")
            target.write_bytes(content)
            expected[member] = paths[entry["path"]]

    candidate_zip = output / "BestClassicWB.zip"
    build_distribution(worktree, stock_zip, cache, candidate_zip)
    manifests = [load_manifest(path) for path in sorted((worktree / "packages").glob("*.json"))]
    verify_zip_delta(base_zip, candidate_zip, expected, catalogue=catalogue_files(manifests),
                     drawers=catalogue_drawers(manifests))
    changed = set(git("diff", "--name-only", "-z", repo=worktree).stdout.decode("utf-8").split("\0")) - {""}
    if changed != {"packages/" + package + ".json", *expected}:
        raise ValueError(f"Unexpected tracked changes in the trial worktree: {sorted(changed)}")
    return git("diff", "--binary", "--full-index", "--no-ext-diff", repo=worktree).stdout


def promote(package, candidate, proposal, run, stock_zip, archive_cache, branch, issue, base_commit,
            verification):
    commit, original_branch = clean_checkout()
    if commit != base_commit:
        raise ValueError("Checkout commit differs from the proposal. Prepare again from this commit.")
    fresh_branch(branch)
    if not issue.strip():
        raise ValueError("Supply the reproduced issue reference with --issue.")
    output = run / "build"
    if output.exists():
        raise ValueError(f"Build output already exists: {output}")

    with TemporaryDirectory(prefix="bcwb-apply-") as directory:
        scratch = Path(directory).resolve()
        worktree = scratch / "checkout"
        with TemporaryDirectory(prefix=".build-", dir=run) as staging:
            staging = Path(staging)
            git("worktree", "add", "--detach", str(worktree), commit)
            try:
                patch = build_patch(worktree, scratch, package, candidate, proposal, run,
                                    stock_zip, archive_cache, staging)
            finally:
                # The tool owns this temporary checkout and its generated changes.
                git("worktree", "remove", "--force", str(worktree))
            if clean_checkout() != (commit, original_branch):
                raise ValueError("The original checkout changed during the build.")
            fresh_branch(branch)
            git("apply", "--check", "--binary", "-", input=patch)
            receipt = {"package": package, "version": candidate["version"], "issue": issue,
                       "branch": branch, "baseCommit": commit, "verification": verification}
            (staging / "application.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
            # Publish the verified build before switching branches so file I/O cannot
            # leave approved checkout changes without their matching release inputs.
            output.mkdir()
            try:
                for artifact in staging.iterdir():
                    artifact.replace(output / artifact.name)
                git("switch", "-c", branch)
                result = git("apply", "--binary", "-", input=patch, check=False)
                if result.returncode:
                    if clean_checkout() == (commit, branch):
                        git("switch", original_branch)
                        git("branch", "-d", branch)
                    raise ValueError(result.stderr.decode("utf-8", errors="replace").strip())
            except (OSError, ValueError):
                for artifact in output.iterdir():
                    artifact.replace(staging / artifact.name)
                output.rmdir()
                raise
    print(f"Applied {package} {candidate['version']} on {branch}. Review with git diff.")
    print(f"Development ZIP and verification evidence: {output}")
