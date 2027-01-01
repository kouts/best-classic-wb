"""Build the public stable update sequence from verified regular archives."""

import json
from pathlib import Path
import re

from release_gate import sha256
from update_archives import (MAX_BYTES, check_fields, check_notes, check_range, check_reader_capacity,
                             json_bytes, step_name, unique_keys, verify_archive)
from updater_payload import validate_version


RELEASES = "https://github.com/kouts/best-classic-wb/releases/download"
FIELDS = {"schema", "baseline", "latest", "packNumber", "enabled", "message", "steps"}
FRESH = {"from", "to", "fresh", "notes"}
REGULAR = FRESH | {"updater", "url", "bytes", "sha256"}


def asset_url(before, after):
    return f"{RELEASES}/v{after}/{step_name(before, after)}"


def validate_catalogue(doc):
    """Only advertise official release assets and a complete, increasing chain."""
    check_fields(doc, FIELDS, "catalogue")
    if type(doc["schema"]) is not int or doc["schema"] != 1:
        raise ValueError("Unsupported catalogue schema.")
    if type(doc["enabled"]) is not bool or not isinstance(doc["steps"], list):
        raise ValueError("Invalid catalogue switch or release list.")
    if type(doc["packNumber"]) is not int or not 0 <= doc["packNumber"] <= MAX_BYTES:
        raise ValueError("Invalid Service Pack number.")
    check_notes(doc["message"])
    current = doc["baseline"]
    validate_version(current)
    for step in doc["steps"]:
        if not isinstance(step, dict) or type(step.get("fresh")) is not bool:
            raise ValueError("Each release needs a fresh-install decision.")
        check_fields(step, FRESH if step["fresh"] else REGULAR, "catalogue step")
        if step["from"] != current:
            raise ValueError(f"Incomplete release sequence at {current}.")
        check_range(current, step["to"])
        check_notes(step["notes"])
        if not step["fresh"]:
            if (type(step["updater"]) is not bool or type(step["bytes"]) is not int
                    or not 0 < step["bytes"] <= MAX_BYTES or not isinstance(step["sha256"], str)
                    or not re.fullmatch("[0-9a-f]{64}", step["sha256"])):
                raise ValueError("Invalid archive identity or updater marker.")
            if step["url"] != asset_url(current, step["to"]):
                raise ValueError("Expected the matching GitHub Release URL.")
        current = step["to"]
    if current != doc["latest"]:
        raise ValueError("The catalogue does not reach its latest release.")
    check_reader_capacity(doc, len(json_bytes(doc)))
    return doc


def read_catalogue(path):
    return validate_catalogue(json.loads(Path(path).read_text(encoding="ascii"), object_pairs_hook=unique_keys))


def catalogue_after(previous, version, *, archive=None, fresh=False, notes=""):
    """Build the next document, preserving suspension and accepting identical retries."""
    validate_version(version)
    if type(fresh) is not bool:
        raise ValueError("Expected a boolean fresh-install decision.")
    if previous is None:
        if archive is not None:
            raise ValueError("The first baseline cannot have an incoming archive.")
        return validate_catalogue({"schema": 1, "baseline": version, "latest": version,
                                   "enabled": True, "message": "", "packNumber": 0, "steps": []})
    validate_catalogue(previous)
    steps = previous["steps"]
    retry = previous["latest"] == version
    if retry and not steps:
        if archive is not None:
            raise ValueError("The first baseline cannot have an incoming archive.")
        return previous
    start = steps[-1]["from"] if retry else previous["latest"]
    check_range(start, version)
    entry = {"from": start, "to": version, "fresh": fresh}
    if fresh:
        if archive is not None:
            raise ValueError("A fresh installation cannot advertise an update.")
        entry["notes"] = notes
    else:
        if archive is None:
            raise ValueError("A verified update is required.")
        path = Path(archive)
        manifest = verify_archive(path, required_kind="update")
        if (manifest["from"], manifest["to"]) != (start, version):
            raise ValueError("The update does not cover the adjacent releases.")
        entry.update(notes=manifest["notes"], updater=manifest["updater"],
                     bytes=path.stat().st_size, sha256=sha256(path), url=asset_url(start, version))
    if retry:
        if steps[-1] != entry:
            raise ValueError("A different release is already advertised for this version.")
        return previous
    return validate_catalogue(previous | {"latest": version, "steps": [*steps, entry]})
