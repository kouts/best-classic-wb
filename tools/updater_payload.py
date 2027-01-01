"""Build the updater and its installed version as part of versioned BCWB media."""

from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from package import REPO

VERSION_FILE = "S/BCWB-Version"
INSTALL_MARKER = VERSION_FILE + ".install"
HUNK_HEADER = b"\x00\x00\x03\xf3"
PROGRAM = "System/BCWBUpdate"
ICON = PROGRAM + ".info"
NOTICE = "Locale/Help/BCWBUpdate.license"
RECOVERY = "Locale/Help/BCWBUpdate-Recovery.txt"
GUIDE = "Locale/Help/BCWBUpdate.guide"
GUIDE_ICON = GUIDE + ".info"
TLS_DIR = "Libs/BCWBUpdate"
TLS = TLS_DIR + "/tls.library"
ROOTS = TLS_DIR + "/certificates"
PROTECTION = {PROGRAM: 0, ICON: 2, NOTICE: 2, RECOVERY: 2, GUIDE: 2, GUIDE_ICON: 2,
              VERSION_FILE: 2, TLS: 2, ROOTS: 2}


def media_path(path):
    return INSTALL_MARKER if path == VERSION_FILE else path


def finalize_installer(contents):
    """Expose the installed version only after all installer operations succeed."""
    anchor = b"; End of script."
    if contents.count(anchor) != 1:
        raise ValueError("Expected the end marker in the BCWB installer.")
    newline = b"\r\n" if b"\r\n" in contents else b"\n"
    command = f'RENAME "SYS:{INSTALL_MARKER}" "SYS:{VERSION_FILE}"'.encode("ascii")
    return contents.replace(anchor, newline.join([b"FAILAT 5", command, b"", anchor]))


def validate_version(version):
    parts = version.split(".") if isinstance(version, str) else []
    if len(parts) != 3 or not all(re.fullmatch("0|[1-9][0-9]{0,8}", part) for part in parts):
        raise ValueError(f"Expected a stable release version: {version!r}")
    return tuple(map(int, parts))


def build_payload(version, scratch):
    validate_version(version)
    source = REPO / "native/BCWBUpdate"
    with TemporaryDirectory(dir=scratch) as work:
        subprocess.run(["make", "-C", str(source), "native", f"BUILD_DIR={Path(work).resolve()}"], check=True)
        executable = (Path(work) / "BCWBUpdate").read_bytes()
    if not executable.startswith(HUNK_HEADER):
        raise ValueError("Expected a native Amiga Hunk executable.")
    vendor = source / "vendor"
    network = vendor / "aminetxduo"
    notice = ("BCWBUpdate\n\njsmn\n" + (vendor / "jsmn/LICENSE").read_text(encoding="utf-8")
              + "\nWjCryptLib SHA-256\n" + (vendor / "wjcryptlib/UNLICENSE").read_text(encoding="utf-8")
              + "\nAmiNetXDuo 1.0.0\n" + (network / "LICENSE").read_text(encoding="ascii")
              + "\n" + (network / "NOTICE").read_text(encoding="ascii"))
    return {
        PROGRAM: executable, ICON: (source / "BCWBUpdate.info").read_bytes(),
        NOTICE: notice.encode("latin-1"), VERSION_FILE: (version + "\n").encode("ascii"),
        RECOVERY: (REPO / "docs" / Path(RECOVERY).name).read_text(encoding="ascii").encode("ascii"),
        GUIDE: (source / Path(GUIDE).name).read_bytes(),
        GUIDE_ICON: (source / Path(GUIDE_ICON).name).read_bytes(),
        TLS: (network / "tls.library").read_bytes(), ROOTS: (network / "certificates").read_bytes(),
    }
