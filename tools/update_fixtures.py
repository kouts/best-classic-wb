"""Generate disposable offline updater fixtures, isolated from the release catalogue."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil

from distribution import changes, disk_inventory
from package import ADFSVolume, BlkDevFactory, FSString, REPO, metadata
from update_archives import build_pack, build_update
from updater_payload import ICON, PROGRAM, VERSION_FILE


APPLICATION = "Tools/BCWB Test/Viewer"
SETTINGS = "Tools/BCWB Test/Settings"
ADDITION = "Tools/BCWB Test/Café"
RETIRED = "Tools/BCWB Test/Old"
UNMANAGED = RETIRED + "/Nested/Local"
HOOK = b'Echo "Checking BCWB test files"\nQuit 0\n'
INTERRUPT = (b'If EXISTS SYS:Temp/BCWB-Test-Stop\n'
             b'  Echo "Fixture requested a stop"\n  Quit 10\nEndIf\n'
             b'Echo "Fixture can finish"\nQuit 0\n')


def fixture(label, *, updater=None):
    """Describe each expected installation independently of the archive planner."""
    files = {
        "Tools/BCWB Test": None,
        APPLICATION: f'Echo "Viewer {label}"\n'.encode("ascii"),
        SETTINGS: b"show=all\n",
    }
    if label != "A":
        files[ADDITION] = b"New in B\n"
    if label != "C":
        files.update({
            RETIRED: None, RETIRED + ".info": b"outer icon",
            RETIRED + "/Nested": None, RETIRED + "/Nested.info": b"nested icon",
            RETIRED + "/Nested/Retired": b"old content",
        })
    if updater is not None:
        files[PROGRAM] = updater
    entries = []
    for path, data in files.items():
        drawer = data is None
        entry = {"path": path, "type": "directory" if drawer else "file",
                 "protection": 0 if drawer else 2, "comment": ""}
        if not drawer:
            entry.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        if path == APPLICATION:
            entry["protection"] = 64
        if path == PROGRAM:
            entry["protection"] = 0
        if path == SETTINGS and label != "A":
            entry.update(protection=0, comment="Préférences")
        entries.append(entry)
    return {"schema": 1, "version": "90.0." + str("ABC".index(label)), "entries": entries}, files


def stage_disk(reference, output, label, program, *, viewer=None, customized=False, stop=False):
    """Create a new, bootable test copy and check every installed entry before use."""
    doc, files = fixture(label)
    volume_name, expected = disk_inventory(reference)
    for entry in doc["entries"]:
        expected[entry["path"]] = {k: v for k, v in entry.items() if k != "path"}
    if viewer is not None:
        # A local replacement can also be sized to exercise a backup shortfall.
        files[APPLICATION] = viewer
        expected[APPLICATION].update(bytes=len(viewer), sha256=hashlib.sha256(viewer).hexdigest())
    if customized:
        if label != "A":
            raise ValueError("The collision and retained drawer cases start at A.")
        for path, content in ((ADDITION, b"Local collision\n"), (UNMANAGED, b"Keep me\n")):
            files[path] = content
            expected[path] = {"type": "file", "protection": 2, "comment": "Local copy",
                              "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    if stop:
        name = "Temp/BCWB-Test-Stop"
        files[name] = b"Stop\n"
        expected[name] = {"type": "file", "protection": 2, "comment": "",
                          "bytes": len(files[name]), "sha256": hashlib.sha256(files[name]).hexdigest()}
    for name, content, mask in (
        (PROGRAM, Path(program).read_bytes(), 0),
        (ICON, (REPO / "native/BCWBUpdate/BCWBUpdate.info").read_bytes(), 2),
        (VERSION_FILE, (doc["version"] + "\n").encode("ascii"), 2),
    ):
        files[name] = content
        expected[name] = {"type": "file", "protection": mask, "comment": "", "bytes": len(content),
                          "sha256": hashlib.sha256(content).hexdigest()}
    with Path(reference).open("rb") as source, Path(output).open("xb") as target:
        shutil.copyfileobj(source, target)
    device = BlkDevFactory().open(str(output), read_only=False)
    try:
        disk = ADFSVolume(device)
        disk.open()
        for name, content in files.items():
            path = PurePosixPath(name)
            parent = disk.get_path_name(FSString(str(path.parent)))
            if parent is None or disk.get_path_name(FSString(name)) is not None:
                raise ValueError(f"Expected an unused fixture path on a pre-updater installation: {name}")
            info = metadata(expected[name])
            if content is None:
                parent.create_dir(FSString(path.name), info)
            else:
                parent.create_file(FSString(path.name), content, info).flush()
        disk.close()
    finally:
        device.close()
    actual_name, actual = disk_inventory(output)
    if volume_name != actual_name or expected != actual:
        raise ValueError(f"Unexpected test disk contents: {changes(expected, actual)}")


def generate(root, *, retry=False, updaters=None):
    """Optionally include a real updater upgrade in A to B, leaving B to C unchanged."""
    original = replacement = None
    if updaters is not None:
        original, replacement = (Path(path).read_bytes() for path in updaters)
        if not original or not replacement or original == replacement:
            raise ValueError("Provide two distinct nonempty builds of BCWBUpdate.")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    versions = {}
    for label in "ABC":
        document, files = fixture(label, updater=original if label == "A" else replacement)
        versions[label] = document
        (root / f"{label}.json").write_text(json.dumps(document, indent=2) + "\n", encoding="ascii")
        for path, content in files.items():
            dest = root / label / path
            if content is None:
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
        version = root / label / "S/BCWB-Version"
        version.parent.mkdir()
        version.write_text(document["version"] + "\n", encoding="ascii", newline="\n")
    hook = root / "PreInstall"
    hook.write_bytes(HOOK)
    notes = "Add Café and update Viewer and settings."
    if updaters is not None:
        notes += " Relaunch BCWBUpdate after this step."
    build_update(versions["A"], versions["B"], root / "B", root / "AB.lha",
                 notes=notes, pre_install=hook)
    build_update(versions["B"], versions["C"], root / "C", root / "BC.lha",
                 notes="Update Viewer and remove the old drawers.")
    if retry:
        post = root / "PostInstall"
        post.write_bytes(INTERRUPT)
        build_update(versions["B"], versions["C"], root / "C", root / "BC-retry.lha",
                     notes="Retry test with a repeatable post-install hook.", post_install=post)
        build_pack([root / "AB.lha", root / "BC-retry.lha"], root / "AC-retry.lha",
                   number=1, notes="Remove SYS:Temp/BCWB-Test-Stop before retrying.")
    return build_pack([root / "AB.lha", root / "BC.lha"], root / "AC.lha",
                      number=1, notes="Service Pack 1 for BCWB 90.0.0 through 90.0.2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New fixture directory")
    parser.add_argument("--retry", action="store_true", help="Also generate the interrupted-step pack.")
    parser.add_argument("--updaters", nargs=2, type=Path, metavar=("ORIGINAL", "REPLACEMENT"),
                        help="Replace the running updater in the first step.")
    args = parser.parse_args()
    print(json.dumps(generate(args.output, retry=args.retry, updaters=args.updaters), indent=2))
