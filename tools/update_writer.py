"""Write BCWB LHAs with the same pinned toolchain used for the Amiga program."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def write_lha(directory, archive, members):
    """Mount only the staging tree and writer, returning the checked LHA on stdout."""
    script = Path(__file__).resolve()
    image = (script.parents[1] / "native/BCWBUpdate/gcc-image").read_text().strip()
    # LhA records the numeric uid and gid in each member's extended header.
    command = [
        os.environ.get("DOCKER", "docker"), "run", "--rm", "--pull=never", "--network=none",
        "--user", "1000:1000", "-i", "-e", "LC_ALL=C", "-e", "TZ=UTC",
        "-v", f"{Path(directory).resolve()}:/input:ro", "-v", f"{script}:/pack.py:ro",
        image, "python3", "/pack.py",
    ]
    with Path(archive).open("xb") as output:
        subprocess.run(command, input=json.dumps(list(members)).encode("ascii"), stdout=output, check=True)


def package(members):
    # Stage raw Amiga names inside the container, independent of host filesystem encoding.
    files = []
    for name in members:
        raw = name.encode("latin-1")
        os.makedirs(os.path.dirname(raw) or b".", exist_ok=True)
        shutil.copyfile("/input/" + name, raw)
        os.chmod(raw, 0o644)
        os.utime(raw, (946684800, 946684800))  # 2000-01-01 UTC
        files.append(raw)
    # Identical conversion settings leave the single-byte names unchanged.
    flags = ["--system-kanji-code=sjis", "--archive-kanji-code=sjis", "update.lha"]
    subprocess.run(["lha", "-aq2o6", *flags, *files], stdout=sys.stderr, check=True)
    subprocess.run(["lha", "-tq", *flags], stdout=subprocess.DEVNULL, check=True)
    with open("update.lha", "rb") as source:
        shutil.copyfileobj(source, sys.stdout.buffer)


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        os.chdir(work)
        package(json.load(sys.stdin))
