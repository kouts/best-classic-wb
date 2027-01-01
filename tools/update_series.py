"""Plan cumulative Service Packs from verified sequential BCWB releases."""

import argparse
import json
from pathlib import Path
import re
import subprocess

from release_gate import sha256
from update_inventory import validate_version


def plain_notes(text):
    """Strip the heading, commit and issue markup produced by semantic-release."""
    text = re.sub(r"(?m)^#{1,6}\s+", "", text)
    text = re.sub(r" \(\[[0-9a-f]{7,40}\]\(https://[^)]+/commit/[0-9a-f]+\)\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", text)
    text = re.sub(r"(?m)^\* ", "- ", text)
    text = re.sub(r"(\*\*|`)(.+?)\1", r"\2", text)
    return re.sub(r"\n{3,}", "\n\n", text.strip())


def pack_plan(catalogue):
    """The last explicit fresh install resets the range but never the pack number."""
    current = catalogue["baseline"]
    validate_version(current)
    steps = []
    for step in catalogue["steps"]:
        target = step["to"]
        if step["from"] != current or validate_version(target) <= validate_version(current):
            raise ValueError(f"Broken release sequence at {current}.")
        if step["fresh"] is True:
            steps.clear()
        elif step["fresh"] is False:
            steps.append(step)
        else:
            raise ValueError("Missing or invalid fresh-install decision.")
        current = target
    if current != catalogue["latest"] or not steps:
        raise ValueError("No complete update sequence from this baseline.")
    previous = catalogue["packNumber"]
    if type(previous) is not int or previous < 0:
        raise ValueError("Invalid previous Service Pack number.")
    number = previous + 1
    start = steps[0]["from"]
    filename = f"BCWB-SP{number}-{start}-to-{current}.lha"
    notes = [f"Service Pack {number} for BCWB {start} through {current}"]
    for step in steps:
        notes.append(f"{step['to']}\n{plain_notes(step['notes'])}")
    return filename, number, steps, "\n\n".join(notes)


def build_service_pack(catalogue, archives, destination):
    """Require the original published update bytes even if an archive was repacked."""
    from update_archives import build_pack, step_name

    filename, number, steps, notes = pack_plan(catalogue)
    updates = []
    for step in steps:
        path = Path(archives) / step_name(step["from"], step["to"])
        if type(step["updater"]) is not bool or type(step["bytes"]) is not int:
            raise ValueError(f"Invalid release data for {path.name}")
        if path.stat().st_size != step["bytes"] or sha256(path) != step["sha256"]:
            raise ValueError(f"Original update required: {path.name}")
        updates.append(path)
    output = Path(destination) / filename
    pack = build_pack(updates, output, number=number, notes=notes)
    for expected, member in zip(steps, pack["steps"], strict=True):
        if any(expected[key] != member[key] for key in ("from", "to", "updater", "bytes", "sha256")):
            output.unlink()
            raise ValueError("Service Pack member differs from the release catalogue.")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, required=True)
    parser.add_argument("--archives", type=Path, required=True, help="Directory of original update LHAs")
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    try:
        releases = json.loads(args.catalogue.read_text(encoding="utf-8"))
        print(build_service_pack(releases, args.archives, args.destination))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
