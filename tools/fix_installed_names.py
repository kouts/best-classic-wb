"""One-time migration: give accented installed paths in the manifests their Amiga spelling.

The catalogue recorded the names that Amiga UnZip made from the UTF-8 names of the 2.x ZIPs,
such as "franÃ§ais" for "français". The ZIP now carries ISO-8859-1 names.
"""

import json
from pathlib import PurePosixPath
import re
import sys

from distribution import PAYLOAD, guest_name, tracked_sources
from package import REPO


STRING = re.compile(r'"(?:[^"\\]|\\.)*"')


def garbled_names(sources):
    """Map the old installed path of each payload file and drawer to its correct spelling."""
    names = {}
    for source in sources:
        if source.startswith(PAYLOAD):
            path = PurePosixPath(source.removeprefix(PAYLOAD))
            for item in (path, *path.parents):
                if guest_name(str(item)) != str(item):
                    names[guest_name(str(item))] = str(item)
    return names


def rename_paths(text, names):
    """Replace every JSON string that is an old installed path, leaving the formatting alone."""
    count = 0

    def replace(match):
        nonlocal count
        value = json.loads(match[0])
        if value not in names:
            return match[0]
        count += 1
        return json.dumps(names[value], ensure_ascii=False)

    return STRING.sub(replace, text), count


def main():
    names = garbled_names(tracked_sources())
    total = 0
    for path in sorted((REPO / "packages").glob("*.json")):
        text, count = rename_paths(path.read_bytes().decode("utf-8"), names)
        if count:
            path.write_bytes(text.encode("utf-8"))
            print(f"{path.stem}: {count}")
            total += count
    print(f"Renamed {total} installed paths.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
