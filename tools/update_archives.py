"""Build and verify BCWBUpdate LHAs from verified release inventories."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, is_zipfile

from prepare_update import compare
from update_inventory import release_payload, validate_entry, validate_inventory, validate_version
from update_lha import CHUNK_SIZE, LhaReader
from update_series import plain_notes
from update_writer import write_lha
from updater_payload import HUNK_HEADER, PROGRAM


MANIFEST = "manifest.json"
UPDATER = PROGRAM.lower()
HOOKS = ("PreInstall", "PostInstall")
MAX_BYTES = 0x7fffffff
MAX_MANIFEST = 1024 * 1024
MAX_TOKENS = 65536
COMMON = {"schema", "kind", "from", "to", "notes"}


def json_bytes(document):
    return (json.dumps(document, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def check_reader_capacity(document, size):
    # Match the native reader. Every value, container and object key uses one jsmn token.
    if size > MAX_MANIFEST:
        raise ValueError("Manifest exceeds the native reader's 1 MiB limit.")
    count = 0
    pending = [document]
    while pending:
        value = pending.pop()
        count += 1
        if isinstance(value, dict):
            count += len(value)
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        if count + len(pending) > MAX_TOKENS:
            raise ValueError("Manifest exceeds the native reader's token limit.")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result


def check_fields(value, fields, label):
    if not isinstance(value, dict) or value.keys() != fields:
        raise ValueError(f"Unexpected {label} fields.")


def check_range(before, after):
    if validate_version(before) >= validate_version(after):
        raise ValueError(f"Release version must advance: {before} to {after}")


def check_notes(notes):
    if not isinstance(notes, str):
        raise ValueError("Release notes must be plain text.")
    if "\0" in notes:
        raise ValueError("Release notes cannot contain NUL.")
    notes.encode("utf-8")


def ordered_removals(entries):
    drawers = {entry["path"].lower(): entry["path"] for entry in entries if entry["type"] == "directory"}
    operations = []
    icons = {}
    for entry in sorted(entries, key=lambda entry: entry["path"].lower()):
        key = entry["path"].lower()
        operation = dict(entry, action="remove")
        if entry["type"] == "directory":
            continue
        if key.endswith(".info") and key[:-5] in drawers:
            icons[key[:-5]] = dict(operation, after_drawer=drawers[key[:-5]])
        else:
            operations.append(operation)
    drawer_entries = (entry for entry in entries if entry["type"] == "directory")
    for entry in sorted(drawer_entries, key=lambda entry: (-entry["path"].count("/"), entry["path"].lower())):
        operations.append(dict(entry, action="remove"))
        icon = icons.get(entry["path"].lower())
        if icon is not None:
            operations.append(icon)
    return operations


def changes_updater(operations):
    return any(operation["action"] != "remove" and operation["type"] == "file"
               and operation["path"].lower() == UPDATER for operation in operations)


def plan_update(before, after, *, notes=""):
    """Compare two inventory documents without accessing any payload files."""
    previous = validate_inventory(before)
    target = validate_inventory(after)
    check_range(before["version"], after["version"])
    check_notes(notes)
    delta = compare(previous, target)
    removals = delta["removed"]
    writes = [dict(entry, action="add") for entry in delta["added"]]
    for change in delta["changed"]:
        old, new = change["before"], change["after"]
        if old["path"] != new["path"] or old["type"] != new["type"]:
            removals.append(old)
            writes.append(dict(new, action="add"))
        else:
            writes.append(dict(new, action="replace"))
    writes.sort(key=lambda operation: (operation["path"].count("/"), operation["path"].lower()))
    operations = ordered_removals(removals) + writes
    manifest = {
        "schema": 1, "kind": "update", "from": before["version"], "to": after["version"],
        "notes": notes, "updater": changes_updater(operations), "operations": operations, "hooks": [],
    }
    update_members(manifest)
    return manifest


def content_identity(chunks, label, *, destination=None, limit=MAX_BYTES, header=b""):
    checksum = hashlib.sha256()
    size = 0
    for chunk in chunks:
        if size < len(header) and not chunk.startswith(header[size:size + len(chunk)]):
            raise ValueError(f"{label} lacks the Amiga Hunk executable header.")
        size += len(chunk)
        if size > limit:
            raise ValueError(f"{label} exceeds the expected file size.")
        checksum.update(chunk)
        if destination is not None:
            destination.write(chunk)
    if size < len(header):
        raise ValueError(f"Incomplete executable header: {label}")
    return {"bytes": size, "sha256": checksum.hexdigest()}


def copy_file(source, destination, *, limit=MAX_BYTES):
    if not source.is_file():
        raise ValueError(f"Expected a regular source file: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as stream, destination.open("xb") as target:
        return content_identity(iter(lambda: stream.read(CHUNK_SIZE), b""), source.name,
                                destination=target, limit=limit)


def check_identity(actual, expected, label):
    if actual["bytes"] != expected["bytes"]:
        raise ValueError(f"File size mismatch: {label}")
    if actual["sha256"] != expected["sha256"]:
        raise ValueError(f"SHA-256 mismatch: {label}")


def select_payload(source, entries, scratch):
    source = Path(source)
    if source.is_symlink():
        raise ValueError("Supply the payload directory or ZIP directly.")
    if source.is_dir():
        return source.resolve()
    if not source.is_file() or not is_zipfile(source):
        raise ValueError("Payload must be a directory or a distribution ZIP.")
    scratch.mkdir()
    release_payload(source, entries, scratch)
    return scratch.resolve()


def new_output(output):
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


def publish_archive(output, work, stage, manifest, members):
    data = json_bytes(manifest)
    check_reader_capacity(manifest, len(data))
    (stage / MANIFEST).write_bytes(data)
    archive = work / "staged.lha"
    write_lha(stage, archive, [MANIFEST, *members])
    if verify_archive(archive) != manifest:
        raise ValueError("Written LHA does not contain its generated manifest.")
    os.link(archive, output)


def build_update(before, after, payload, output, *, notes="", pre_install=None, post_install=None):
    """Write an update LHA after verifying payload bytes against the new inventory."""
    manifest = plan_update(before, after, notes=notes)
    files = [operation for operation in manifest["operations"]
             if operation["type"] == "file" and operation["action"] != "remove"]
    output = new_output(output)
    with TemporaryDirectory(prefix=".bcwbupdate-", dir=output.parent) as folder:
        work = Path(folder)
        stage = work / "members"
        stage.mkdir()
        root = select_payload(payload, files, work / "payload")
        members = []
        for entry in files:
            source = (root / entry["path"]).resolve()
            if not source.is_relative_to(root):
                raise ValueError(f"Payload file is outside the source directory: {entry['path']}")
            name = "Files/" + entry["path"]
            actual = copy_file(source, stage / name, limit=entry["bytes"])
            check_identity(actual, entry, entry["path"])
            members.append(name)
        for name, source in zip(HOOKS, (pre_install, post_install)):
            if source is not None:
                identity = copy_file(Path(source), stage / name)
                manifest["hooks"].append({"path": name, **identity})
                members.append(name)
        publish_archive(output, work, stage, manifest, members)
    return manifest


def step_name(before, after):
    return f"Update-{before}-to-{after}.lha"


def check_pack_number(number):
    if type(number) is not int or not 1 <= number <= MAX_BYTES:
        raise ValueError("Service Pack number must be a positive integer.")


def build_pack(updates, output, *, number, notes=""):
    """Verify and bundle original regular update archives in release order."""
    check_pack_number(number)
    check_notes(notes)
    output = new_output(output)
    steps = []
    with TemporaryDirectory(prefix=".bcwbupdate-", dir=output.parent) as folder:
        work = Path(folder)
        stage = work / "members"
        stage.mkdir()
        staged_update = work / "original.lha"
        for update in updates:
            identity = copy_file(Path(update), staged_update)
            manifest = verify_archive(staged_update, required_kind="update")
            before, after = manifest["from"], manifest["to"]
            if steps and steps[-1]["to"] != before:
                raise ValueError(f"Service Pack steps do not join at {before}.")
            name = step_name(before, after)
            staged_update.rename(stage / name)
            steps.append({"from": before, "to": after, "updater": manifest["updater"],
                          "path": name, **identity})
        if not steps:
            raise ValueError("Supply at least one regular update for a Service Pack.")
        manifest = {"schema": 1, "kind": "pack", "from": steps[0]["from"], "to": steps[-1]["to"],
                    "notes": notes, "number": number, "steps": steps}
        publish_archive(output, work, stage, manifest, [step["path"] for step in steps])
    return manifest


def check_file_record(entry):
    if type(entry["bytes"]) is not int or not 0 <= entry["bytes"] <= MAX_BYTES:
        raise ValueError(f"Invalid file size: {entry['path']}")
    if not isinstance(entry["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
        raise ValueError(f"Invalid SHA-256: {entry['path']}")


def update_members(manifest):
    operations, hooks = manifest["operations"], manifest["hooks"]
    if type(manifest["updater"]) is not bool or not isinstance(operations, list) or not isinstance(hooks, list):
        raise ValueError("Invalid update marker, operations or hooks.")
    expected = {}
    removals, writes = {}, {}
    for index, operation in enumerate(operations):
        if not isinstance(operation, dict) or operation.get("action") not in ("add", "replace", "remove"):
            raise ValueError("Invalid update operation.")
        entry = {key: value for key, value in operation.items() if key not in ("action", "after_drawer")}
        validate_entry(entry)
        key = entry["path"].lower()
        action = operation["action"]
        if action == "remove":
            if key in removals or writes:
                raise ValueError(f"Repeated or out-of-order removal: {entry['path']}")
            removals[key] = (index, operation)
        else:
            if "after_drawer" in operation or key in writes or (key in removals and action != "add"):
                raise ValueError(f"Invalid addition or replacement: {entry['path']}")
            writes[key] = index
            if entry["type"] == "file":
                expected["Files/" + entry["path"]] = entry

    if UPDATER in removals or UPDATER in writes:
        updater_index = writes.get(UPDATER)
        if updater_index is None or operations[updater_index]["type"] != "file":
            raise ValueError("System/BCWBUpdate requires a replacement file in the same step.")
        # AmigaDOS read and execute inhibit bits, plus the script flag.
        if operations[updater_index]["protection"] & (8 | 2 | 64):
            raise ValueError("The updater replacement must be readable, executable and not a script.")

    for key, (index, operation) in removals.items():
        drawer = removals.get(key[:-5]) if operation["type"] == "file" and key.endswith(".info") else None
        if drawer is not None and drawer[1]["type"] == "directory":
            if index <= drawer[0] or operation.get("after_drawer") != drawer[1]["path"]:
                raise ValueError(f"Drawer icon removal must follow its drawer: {operation['path']}")
        elif "after_drawer" in operation:
            raise ValueError(f"Unexpected drawer removal reference: {operation['path']}")

        for parent in PurePosixPath(key).parents:
            retired = removals.get(parent.as_posix())
            if retired is not None and (retired[1]["type"] != "directory" or index >= retired[0]):
                raise ValueError(f"Child removal must precede its drawer: {operation['path']}")

    for key, index in writes.items():
        for parent in PurePosixPath(key).parents:
            parent_index = writes.get(parent.as_posix())
            if parent_index is None:
                continue
            parent_operation = operations[parent_index]
            if parent_operation["type"] != "directory":
                raise ValueError(f"File used as a parent drawer: {parent}")
            if parent_index > index and parent_operation["action"] == "add":
                raise ValueError(f"New parent must precede its child: {operations[index]['path']}")

    if manifest["updater"] != changes_updater(operations):
        raise ValueError("Updater marker does not match the operations.")
    names = []
    for hook in hooks:
        check_fields(hook, {"path", "bytes", "sha256"}, "hook")
        name = hook["path"]
        if name not in HOOKS or name in names:
            raise ValueError(f"Unexpected or repeated hook: {name!r}")
        check_file_record(hook)
        expected[name] = hook
        names.append(name)
    if names != sorted(names, key=HOOKS.index):
        raise ValueError("PreInstall must precede PostInstall.")
    return expected


def pack_members(manifest):
    check_pack_number(manifest["number"])
    steps = manifest["steps"]
    if not isinstance(steps, list) or not steps:
        raise ValueError("Expected at least one Service Pack step.")
    expected = {}
    previous = manifest["from"]
    for step in steps:
        check_fields(step, {"from", "to", "updater", "path", "bytes", "sha256"}, "step")
        check_range(step["from"], step["to"])
        if step["from"] != previous or type(step["updater"]) is not bool:
            raise ValueError("Unexpected Service Pack step version or updater marker.")
        name = step_name(step["from"], step["to"])
        if step["path"] != name:
            raise ValueError(f"Expected Service Pack member name: {name}")
        check_file_record(step)
        expected[name] = step
        previous = step["to"]
    if previous != manifest["to"]:
        raise ValueError("Final Service Pack step differs from the target version.")
    return expected


def read_manifest(archive):
    with LhaReader(archive) as reader:
        for name, size in reader.members():
            if name == MANIFEST:
                if not 0 <= size <= MAX_MANIFEST:
                    raise ValueError("Invalid manifest size.")
                data = b"".join(reader.chunks())
                if len(data) != size:
                    raise ValueError("Manifest size differs from its LHA header.")
                try:
                    document = json.loads(data.decode("ascii"), object_pairs_hook=unique_keys)
                    check_reader_capacity(document, size)
                    return document, data
                except (ValueError, RecursionError) as error:
                    raise ValueError(f"Invalid manifest JSON: {error}") from error
    raise ValueError(f"{Path(archive).name}: missing {MANIFEST}")


def verify_members(archive, expected, steps):
    seen = set()
    with LhaReader(archive) as reader:
        for name, size in reader.members():
            if name in seen or name not in expected:
                raise ValueError(f"Unexpected or repeated LHA member: {name}")
            seen.add(name)
            entry = expected[name]
            if size != entry["bytes"]:
                raise ValueError(f"LHA header size mismatch: {name}")
            if name in steps:
                with TemporaryDirectory(prefix="bcwbupdate-step-") as folder:
                    member = Path(folder) / name
                    with member.open("xb") as target:
                        actual = content_identity(reader.chunks(), name, destination=target, limit=size)
                    check_identity(actual, entry, name)
                    manifest = verify_archive(member, required_kind="update")
                    if any(manifest[key] != entry[key] for key in ("from", "to", "updater")):
                        raise ValueError(f"Service Pack index differs from its update: {name}")
            else:
                header = HUNK_HEADER if name.lower() == "files/" + UPDATER else b""
                check_identity(content_identity(reader.chunks(), name, limit=size, header=header), entry, name)
    if seen != expected.keys():
        raise ValueError(f"Missing LHA members: {', '.join(sorted(expected.keys() - seen))}")


def verify_archive(archive, *, required_kind=None):
    """Verify an LHA's exact member set, sizes, digests and update or pack manifest."""
    if not 0 < Path(archive).stat().st_size <= MAX_BYTES:
        raise ValueError("Archive size outside the native reader's supported range.")
    manifest, data = read_manifest(archive)
    if not isinstance(manifest, dict) or type(manifest.get("schema")) is not int or manifest["schema"] != 1:
        raise ValueError("Expected a schema 1 archive manifest.")
    kind = manifest.get("kind")
    if kind not in ("update", "pack") or (required_kind is not None and kind != required_kind):
        raise ValueError(f"Unexpected archive kind: {kind!r}")
    check_fields(manifest, COMMON | ({"updater", "operations", "hooks"} if kind == "update"
                                    else {"number", "steps"}), kind)
    check_range(manifest["from"], manifest["to"])
    check_notes(manifest["notes"])
    members = update_members(manifest) if kind == "update" else pack_members(manifest)
    steps = set(members) if kind == "pack" else set()
    members[MANIFEST] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    verify_members(archive, members, steps)
    return manifest


def inventory(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    update = commands.add_parser("update", help="Build one regular update LHA.")
    for name in ("before", "after", "payload", "output"):
        update.add_argument("--" + name, required=True, type=Path)
    for name in ("pre-install", "post-install"):
        update.add_argument("--" + name, type=Path)
    pack = commands.add_parser("pack", help="Bundle consecutive original update LHAs.")
    pack.add_argument("--number", required=True, type=int)
    pack.add_argument("--output", required=True, type=Path)
    pack.add_argument("updates", type=Path, nargs="+")
    for producer in (update, pack):
        producer.add_argument("--notes", type=Path, help="UTF-8 release notes converted to plain text.")
    verify = commands.add_parser("verify", help="Verify an update or Service Pack LHA.")
    verify.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "verify":
            document = verify_archive(args.archive)
        else:
            notes = args.notes.read_text(encoding="utf-8") if args.notes else ""
            check_notes(notes)
            notes = plain_notes(notes)
            if args.command == "update":
                document = build_update(inventory(args.before), inventory(args.after), args.payload, args.output,
                                        notes=notes, pre_install=args.pre_install, post_install=args.post_install)
            else:
                document = build_pack(args.updates, args.output, number=args.number, notes=notes)
    except (ValueError, OSError, BadZipFile, RecursionError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(json_bytes(document).decode("ascii"), end="")


if __name__ == "__main__":
    main()
