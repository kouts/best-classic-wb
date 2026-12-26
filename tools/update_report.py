"""Check pinned archives and discover upstream updates without editing the catalogue."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit


REPO = Path(__file__).resolve().parents[1]
MEMBER_EXTRACTORS = {"tar", "7zip", "sds_sfx"}


def content(url):
    # Windows curl uses the system trust store for HTTPS.
    result = subprocess.run(
        ["curl.exe", "--fail", "--silent", "--show-error", "--location",
         "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", "10",
         "--max-time", "25", "--user-agent", "BestClassicWB-catalogue", url],
        capture_output=True,
    )
    if result.returncode:
        error = result.stderr.decode("utf-8", errors="replace").strip()
        raise OSError(f"{url}: {error}")
    return result.stdout


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def catalogue():
    return {
        path.stem: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((REPO / "packages").glob("*.json"))
    }


def save_archive(directory, filename, data, expected):
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError(f"Invalid archive name: {filename}")
    if checksum(data) != expected:
        raise ValueError(f"Checksum mismatch: {filename}")
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / filename
    if destination.exists():
        if checksum(destination.read_bytes()) != expected:
            raise FileExistsError(f"A different local archive already exists: {destination}")
        return
    with TemporaryDirectory(dir=directory) as stage:
        temporary = Path(stage) / filename
        temporary.write_bytes(data)
        temporary.rename(destination)


def fetch_pinned(packages, directory):
    for package in packages.values():
        for filename, source in package["archives"].items():
            destination = directory / filename
            data = destination.read_bytes() if destination.exists() else content(source["url"])
            save_archive(directory, filename, data, source["sha256"])
            print(f"Verified {filename}")


def version_tuple(text, *, allow_letter_revision=False):
    normalized = text.removeprefix("v")
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)+)([a-z]?)", normalized)
    if not match or (match[2] and not allow_letter_revision):
        return None
    return tuple(int(part) for part in match[1].split(".")), match[2]


def version_status(pinned_version, observed_version, *, allow_letter_revision=False):
    pinned = version_tuple(pinned_version, allow_letter_revision=allow_letter_revision)
    observed = version_tuple(observed_version or "", allow_letter_revision=allow_letter_revision)
    if pinned is None or observed is None:
        return "version_unverified"
    if observed > pinned:
        return "newer_release"
    if observed < pinned:
        return "older_release"
    return "same_version"


def github_update(package, candidates, *, advisory=False):
    source = package["updates"]
    url = f"https://api.github.com/repos/{source['repository']}/releases/latest"
    release = json.loads(content(url))
    tag = release["tag_name"]
    observed = tag
    comparison_version = package["version"]
    if advisory:
        comparison_version = source.get("comparisonVersion", package["version"])
        observed = tag.removeprefix("v")
        if "tagPattern" in source:
            try:
                pattern = re.compile(source["tagPattern"])
            except re.error as error:
                raise ValueError(f"Invalid GitHub advisory tag pattern: {error}") from error
            if "version" not in pattern.groupindex:
                raise ValueError("The GitHub advisory tag pattern needs a named version group.")
            match = pattern.fullmatch(tag)
            observed = match["version"] if match else None
    result = {
        "source": url, "release": release.get("html_url"), "observedVersion": observed,
        "status": version_status(comparison_version, observed),
    }
    if advisory:
        result.update(comparisonVersion=comparison_version, releaseTag=tag)
    if result["status"] != "newer_release":
        return result
    assets = [entry for entry in release["assets"] if re.fullmatch(source["assetPattern"], entry["name"])]
    if len(assets) != 1:
        result["status"] = "candidate_asset_ambiguous"
        return result
    asset = assets[0]
    digest = asset.get("digest")
    if advisory:
        return result | {
            "status": "release_advisory",
            "advisoryAsset": {"filename": asset["name"], "url": asset["browser_download_url"],
                              "publisherDigest": digest},
            "manualReview": {"url": release.get("html_url", asset["browser_download_url"]),
                             "reason": source["reason"]},
        }
    result["candidate"] = {
        "filename": asset["name"], "url": asset["browser_download_url"],
        "publisherDigest": digest,
    }
    if candidates is not None:
        data = content(asset["browser_download_url"])
        if len(data) != asset["size"]:
            raise ValueError(f"Unexpected download size: {asset['name']}")
        local_sha = checksum(data)
        if digest is not None and digest != "sha256:" + local_sha:
            raise ValueError(f"Publisher digest mismatch: {asset['name']}")
        save_archive(candidates, asset["name"], data, local_sha)
        result["candidate"]["downloadedSha256"] = local_sha
        result["candidate"]["validation"] = (
            "publisher_digest_matched" if digest else "checksum_calculated_locally"
        )
    return result


def readme_header_values(header, key):
    return [
        value.strip()
        for value in re.findall(rf"^{key}:[ \t]*([^\r\n]+)", header, re.IGNORECASE | re.MULTILINE)
    ]


def readme_versions(source, text, header):
    pattern = source.get("versionPattern")
    if pattern is None:
        return readme_header_values(header, "Version")
    try:
        version_line = re.compile(pattern)
    except re.error as error:
        raise ValueError(f"Invalid readme version pattern: {error}") from error
    if "version" not in version_line.groupindex:
        raise ValueError("The readme version pattern needs a named version group.")
    return [
        match["version"]
        for line in text.splitlines()
        if (match := version_line.fullmatch(line))
    ]


def readme_update(source):
    url = source["url"]
    text = content(url).decode("utf-8-sig", errors="replace").lstrip("\r\n")
    header = re.split(r"\r?\n[ \t]*\r?\n", text, maxsplit=1)[0]
    versions = readme_versions(source, text, header)
    observed = versions[0] if len(versions) == 1 else None
    comparison_version = source["comparisonVersion"]
    result = {
        "source": url, "comparisonVersion": comparison_version, "observedVersion": observed,
        "status": version_status(
            comparison_version, observed, allow_letter_revision=source.get("allowLetterRevision", False)
        ),
    }
    if "manualReview" in source:
        result["manualReview"] = source["manualReview"]
    architecture = source.get("architecture")
    if architecture and readme_header_values(header, "Architecture") != [architecture]:
        return result | {"status": "version_unverified", "detail": f"Expected Architecture: {architecture}"}
    if result["status"] == "newer_release":
        url = source["archiveUrl"]
        result["candidate"] = {
            "filename": Path(urlsplit(url).path).name,
            "url": url,
            "publisherDigest": None,
        }
    return result


class ArchiveLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.extend(value for key, value in attrs if key == "href" and value)


def archive_link_update(package):
    source = package["updates"]
    page = source["url"]
    origin = urlsplit(page).netloc
    try:
        pattern = re.compile(source["assetPattern"])
    except re.error as error:
        raise ValueError(f"Invalid archive filename pattern: {error}") from error
    if "version" not in pattern.groupindex:
        raise ValueError("The archive filename pattern needs a named version group.")
    parser = ArchiveLinkParser()
    parser.feed(content(page).decode("utf-8-sig", errors="replace"))
    matches = {}
    for link in parser.links:
        url = urljoin(page, link)
        parts = urlsplit(url)
        filename = Path(parts.path).name
        match = pattern.fullmatch(filename)
        if match and parts.scheme == "https" and parts.netloc == origin:
            matches[url] = (filename, match["version"])
    result = {"source": page, "comparisonVersion": package["version"]}
    if not matches:
        return result | {"status": "version_unverified"}
    if len(matches) != 1:
        return result | {"status": "candidate_asset_ambiguous",
                         "detail": f"{len(matches)} links match the configured release archive"}
    url, (filename, observed) = next(iter(matches.items()))
    result.update(observedVersion=observed, status=version_status(package["version"], observed))
    if result["status"] == "newer_release":
        result["candidate"] = {"filename": filename, "url": url, "publisherDigest": None}
    return result


def aminet_successor_advisory_update(package):
    source = package["updates"]
    page = source["url"]
    index = urlsplit(page)
    if (index.scheme != "https" or not index.hostname or not index.path.endswith("/")
            or index.query or index.fragment):
        raise ValueError("An Aminet successor advisory needs an HTTPS directory index URL.")
    baseline = source["baselineArchive"]
    baseline_parts = Path(baseline)
    if (baseline_parts.is_absolute() or ".." in baseline_parts.parts or "\\" in baseline
            or baseline_parts.name in {"", "."}):
        raise ValueError("baselineArchive must be a relative Aminet archive path.")
    expected_prefix = index.path.split("/aminet/", 1)[-1]
    if "/aminet/" not in index.path or baseline != expected_prefix + baseline_parts.name:
        raise ValueError("baselineArchive must be in the configured Aminet index directory.")
    try:
        archive_pattern = re.compile(source["archivePattern"])
    except re.error as error:
        raise ValueError(f"Invalid Aminet archive pattern: {error}") from error
    family = source["architecture"]
    if not isinstance(family, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", family):
        raise ValueError("Invalid Aminet architecture family.")
    architecture_pattern = re.compile(rf"{re.escape(family)}(?:[ \t]*>=[ \t]*[0-9]+(?:\.[0-9]+)*)?")
    author_pattern = None
    if "authorPattern" in source:
        try:
            author_pattern = re.compile(source["authorPattern"], re.IGNORECASE)
        except re.error as error:
            raise ValueError(f"Invalid Aminet author pattern: {error}") from error

    parser = ArchiveLinkParser()
    parser.feed(content(page).decode("utf-8-sig", errors="replace"))
    candidates = {}
    index_origin = (index.scheme.lower(), index.hostname.lower(), index.port)
    index_dir = index.path.rstrip("/")
    for link in parser.links:
        try:
            url = urljoin(page, link)
            parts = urlsplit(url)
            origin = (parts.scheme.lower(), parts.hostname.lower() if parts.hostname else None, parts.port)
        except ValueError:
            continue
        filename = Path(parts.path).name
        if (origin != index_origin or parts.path.rsplit("/", 1)[0] != index_dir
                or parts.query or parts.fragment or not archive_pattern.fullmatch(filename)):
            continue
        archive_path = expected_prefix + filename
        if archive_path != baseline:
            candidates[url] = (filename, archive_path)

    result = {"source": page, "baselineArchive": baseline}
    if not candidates:
        return result | {"status": "no_verified_successor"}

    verified = []
    unavailable = []
    for url, (filename, archive_path) in candidates.items():
        readme_url = url.rsplit("/", 1)[0] + "/" + filename.rsplit(".", 1)[0] + ".readme"
        try:
            text = content(readme_url).decode("utf-8-sig", errors="replace").lstrip("\r\n")
        except (OSError, subprocess.SubprocessError) as error:
            unavailable.append((readme_url, str(error)))
            continue
        header = re.split(r"\r?\n[ \t]*\r?\n", text, maxsplit=1)[0]
        replacements = [token for value in readme_header_values(header, "Replaces")
                        for token in re.split(r"[\s,]+", value.strip()) if token]
        architectures = readme_header_values(header, "Architecture")
        authors = readme_header_values(header, "Author")
        if (baseline not in replacements or len(architectures) != 1
                or not architecture_pattern.fullmatch(architectures[0])
                or (author_pattern and (len(authors) != 1 or not author_pattern.search(authors[0])))):
            continue
        verified.append({"filename": filename, "archivePath": archive_path, "url": url, "readme": readme_url})

    if unavailable:
        return result | {"status": "check_failed", "detail": "Could not read candidate readme(s): "
                         + ", ".join(f"{readme_url} ({error})" for readme_url, error in unavailable)}
    if not verified:
        return result | {"status": "no_verified_successor"}
    return result | {
        "status": "release_advisory", "advisoryArchives": verified,
        "detail": "Aminet uploads declaring a replacement: " + ", ".join(item["filename"] for item in verified),
        "manualReview": {"url": verified[0]["readme"], "reason": source["reason"]},
    }


def prerelease_advisory_update(package):
    source = package["updates"]
    page = source["url"]
    origin = urlsplit(page).netloc
    try:
        pattern = re.compile(source["assetPattern"])
    except re.error as error:
        raise ValueError(f"Invalid prerelease filename pattern: {error}") from error
    fields = ("major", "minor", "revision")
    if any(field not in pattern.groupindex for field in fields):
        raise ValueError("The prerelease filename pattern needs named major, minor and revision groups.")
    parser = ArchiveLinkParser()
    parser.feed(content(page).decode("utf-8-sig", errors="replace"))
    matches = {}
    for link in parser.links:
        url = urljoin(page, link)
        parts = urlsplit(url)
        match = pattern.fullmatch(Path(parts.path).name)
        if match and parts.scheme == "https" and parts.netloc == origin:
            key = tuple(int(match[field]) for field in fields)
            matches.setdefault(key, set()).add(url)
    result = {"source": page, "comparisonVersion": package["version"]}
    if not matches:
        return result | {"status": "version_unverified"}
    highest = max(matches)
    pinned_pre = re.fullmatch(r"([0-9]+)\.([0-9]+)\s*pre([0-9]+)", package["version"])
    pinned = version_tuple(package["version"])
    if pinned_pre:
        is_newer = highest > tuple(map(int, pinned_pre.groups()))
    elif pinned is not None and len(pinned[0]) == 2:
        is_newer = highest[:2] > pinned[0]
    else:
        return result | {"status": "version_unverified", "detail": "Expected a major.minor or major.minor preN version."}
    if not is_newer:
        return result | {"status": "no_newer_prerelease"}
    if len(matches[highest]) != 1:
        return result | {"status": "candidate_asset_ambiguous", "detail": "Highest prerelease version has multiple matching links"}
    url = next(iter(matches[highest]))
    observed = ".".join(map(str, highest[:2])) + " pre" + str(highest[2])
    return result | {"status": "prerelease_available", "observedVersion": observed,
                     "advisoryUrl": url,
                     "manualReview": {"url": url, "reason": source["reason"]}}


def archive_member_chain(package, entry):
    if "sourceTransform" in entry:
        raise ValueError(f"Expected an untransformed member for {entry['path']}.")
    nested = package.get("nestedArchives", {})
    name = entry.get("archive")
    chain = []
    while name in nested:
        if name in chain:
            raise ValueError(f"Circular archive mapping at {name}.")
        chain.append(name)
        name = nested[name]["archive"]
    if name not in package["archives"]:
        raise ValueError(f"Expected a pinned archive for {entry['path']}.")
    return [name, *reversed(chain)]


def read_monitored_member(directory, pins, filename, member):
    from package import read_archive_member

    extractor = pins[filename].get("extractor", "tar")
    try:
        return read_archive_member(directory / filename, extractor, member)
    except subprocess.SubprocessError as error:
        raise OSError(f"Could not read {member} from {filename}: {error}") from error


def compare_monitored_member(entry, chain, pins, directory, observed):
    observed_member = pinned_member = entry["sha256"]
    for filename in chain:
        pin = pins[filename]
        if filename not in observed:
            data = read_monitored_member(directory, pins, pin["archive"], pin["source"])
            observed[filename] = checksum(data)
            if observed[filename] != pin["sha256"]:
                save_archive(directory, filename, data, observed[filename])
        if observed[filename] == pin["sha256"] and not entry.get("_forceMemberRead"):
            break
    else:
        observed_member = checksum(read_monitored_member(directory, pins, filename, entry["source"]))
    return {
        "path": entry["path"], "member": entry["source"],
        "pinnedMemberSha256": pinned_member, "observedMemberSha256": observed_member,
    }


def archive_member_update(package, source):
    paths = source["paths"] if "paths" in source else [source["path"]]
    if (not isinstance(paths, list) or not paths
            or any(not isinstance(path, str) or not path for path in paths)
            or len(paths) != len(set(paths))):
        raise ValueError("An archive member check needs unique installed paths.")
    entries = []
    member_sources = source.get("memberSources", {})
    monitor_archives = source.get("monitorArchives", {})
    pinned_names = set(package["archives"]) | set(package.get("nestedArchives", {}))
    if not isinstance(monitor_archives, dict) or pinned_names.intersection(monitor_archives):
        raise ValueError("monitorArchives must be an object with names outside pinned/nested archives.")
    for name, spec in monitor_archives.items():
        if not isinstance(spec, dict) or set(spec) != {"url", "extractor"} or spec["extractor"] not in MEMBER_EXTRACTORS:
            raise ValueError(f"Invalid discovery-only archive definition: {name}.")
    if not isinstance(member_sources, dict):
        raise ValueError("memberSources must be an object keyed by installed path.")
    for path in paths:
        matches = [entry for entry in package["files"] if entry["path"] == path]
        if len(matches) != 1:
            raise ValueError(f"Expected one installed file mapping for {path}.")
        entries.append(dict(matches[0]))
    if any(path not in {entry["path"] for entry in entries} for path in member_sources):
        raise ValueError("memberSources keys must name selected installed paths.")
    for entry in entries:
        if entry["path"] in member_sources:
            override = member_sources[entry["path"]]
            if not isinstance(override, dict) or not {"archive", "source"}.issubset(override) or set(override) - {"archive", "source", "upstreamSha256"}:
                raise ValueError("Each memberSources value needs archive and source fields, with optional upstreamSha256.")
            if "upstreamSha256" in override and (not isinstance(override["upstreamSha256"], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", override["upstreamSha256"])):
                raise ValueError("memberSources upstreamSha256 must be a lowercase SHA-256 digest.")
            if override["archive"] not in package["archives"] and override["archive"] not in monitor_archives:
                raise ValueError("memberSources archive must be pinned or declared in monitorArchives.")
            if not isinstance(override["source"], str) or not override["source"]:
                raise ValueError("memberSources source must be a non-empty member path.")
            entry["archive"] = override["archive"]
            entry["source"] = override["source"]
    chain_package = package | {"archives": package["archives"] | monitor_archives}
    chains = [archive_member_chain(chain_package, entry) for entry in entries]
    pins = chain_package["archives"] | package.get("nestedArchives", {})
    for entry, chain in zip(entries, chains, strict=True):
        for index, name in enumerate(chain):
            pin = pins[name]
            if pin.get("extractor", "tar") not in MEMBER_EXTRACTORS or "payloadOffset" in pin:
                raise ValueError(f"Unsupported member extraction options for {name}.")
            member = pins[chain[index + 1]]["source"] if index + 1 < len(chain) else entry["source"]
            if "memberEncoding" in pin and not member.isascii():
                raise ValueError(f"Non-ASCII monitored member {member} with memberEncoding is unsupported for {name}.")

    roots = dict.fromkeys(chain[0] for chain in chains)
    if len(roots) == 1:
        root, = roots
        urls = {root: source.get("archiveUrl", pins[root]["url"])}
    else:
        overrides = source.get("archiveUrls", {})
        urls = {root: overrides.get(root, pins[root]["url"]) for root in roots}
    forced_roots = {mapping["archive"] for mapping in member_sources.values()}
    with TemporaryDirectory() as temporary:
        directory = Path(temporary)
        observed = {}
        archive_results = {}
        for root, url in urls.items():
            data = content(url)
            digest = checksum(data)
            observed[root] = digest
            pinned_digest = pins[root].get("sha256")
            archive_results[root] = {
                "source": url, "pinnedArchiveSha256": pinned_digest,
                "observedArchiveSha256": digest, "archiveChanged": digest != pinned_digest if pinned_digest else None,
            }
            if digest != pinned_digest or root in forced_roots:
                save_archive(directory, root, data, digest)
        members = []
        for entry, chain in zip(entries, chains, strict=True):
            if entry["path"] in member_sources:
                actual = checksum(read_monitored_member(directory, pins, chain[0], entry["source"]))
                member = {"path": entry["path"], "member": entry["source"],
                          "pinnedMemberSha256": entry["sha256"], "observedMemberSha256": actual}
                override = member_sources[entry["path"]]
                if "upstreamSha256" in override:
                    member["upstreamMemberSha256"] = override["upstreamSha256"]
                members.append(member)
            else:
                members.append(compare_monitored_member(entry, chain, pins, directory, observed))

    if len(archive_results) == 1:
        (root, archive), = archive_results.items()
        result = {"archive": root, **archive}
    else:
        result = {"archives": archive_results}
    result.update(members[0] if len(members) == 1 else {"members": members})
    changed = [member for member in members if member["observedMemberSha256"] != member.get("upstreamMemberSha256", member["pinnedMemberSha256"])]
    upstream_matches = [member for member in members if "upstreamMemberSha256" in member
                        and member["observedMemberSha256"] == member["upstreamMemberSha256"]
                        and member["upstreamMemberSha256"] != member["pinnedMemberSha256"]]
    archive_changed = any(item["archiveChanged"] for item in archive_results.values())
    if changed:
        upstream_changed = [member["path"] for member in changed if "upstreamMemberSha256" in member]
        shipped_changed = [member["path"] for member in changed if "upstreamMemberSha256" not in member]
        detail_parts = []
        if shipped_changed:
            detail_parts.append(f"Shipped file content differs for {', '.join(shipped_changed)}")
        if upstream_changed:
            detail_parts.append(f"Upstream file content differs for {', '.join(upstream_changed)}")
        detail = " and ".join(detail_parts)
        return result | {
            "status": "payload_changed",
            "detail": detail,
            "manualReview": {"url": source["url"], "reason": source["reason"]},
        }
    if upstream_matches:
        paths_text = ", ".join(member["path"] for member in upstream_matches)
        detail = f"Live member content matches the upstream reference for {paths_text}"
        if archive_changed:
            detail += " in the changed source archives"
        detail += ". The shipped file has its own checksum"
        return result | {"status": "same_upstream", "detail": detail}
    detail = f"Shipped file content matches for {', '.join(paths)}"
    if archive_changed:
        detail += " in changed archive container(s)"
    return result | {"status": "same_payload", "detail": detail}


def discover_update(package, candidates):
    holds = package.get("holdUpdates", [])
    if not isinstance(holds, list):
        raise ValueError("holdUpdates must be a list of version and reason objects.")
    keys = set()
    for hold in holds:
        if not isinstance(hold, dict) or set(hold) not in ({"version", "reason"}, {"path", "sha256", "reason"}):
            raise ValueError("Each update hold needs a version or a path and SHA-256, plus a reason.")
        if not all(isinstance(value, str) and value.strip() for value in hold.values()):
            raise ValueError("Update hold values must be nonempty strings.")
        if "sha256" in hold and not re.fullmatch(r"[0-9a-f]{64}", hold["sha256"]):
            raise ValueError("Update hold SHA-256 must be lowercase hexadecimal.")
        key = (hold["path"], hold["sha256"]) if "sha256" in hold else (hold["version"],)
        if key in keys:
            raise ValueError("Update holds must have unique identifiers.")
        keys.add(key)
    result = _discover_update(package, candidates)
    if result.get("status") == "newer_release":
        for hold in holds:
            if "version" in hold and result.get("observedVersion") == hold["version"]:
                result.pop("candidate", None)
                result.update(status="held_update", detail=hold["reason"], hold=hold.copy())
                break
    elif result.get("status") == "payload_changed":
        members = result.get("members", [result])
        changed = [member for member in members if member.get("observedMemberSha256")
                   and member.get("observedMemberSha256") != member.get("pinnedMemberSha256")]
        matched = [hold.copy() for hold in holds if "sha256" in hold and any(
            member.get("path") == hold["path"] and member.get("observedMemberSha256") == hold["sha256"]
            for member in changed)]
        if matched:
            result["heldMembers"] = matched
            if all(any(member.get("path") == hold["path"] and member.get("observedMemberSha256") == hold["sha256"]
                       for hold in matched) for member in changed):
                result.update(status="held_update", detail="; ".join(hold["reason"] for hold in matched))
    return result


def _discover_update(package, candidates):
    source = package.get("updates")
    if source is None:
        return {"status": "pinned_archive_check_only"}
    kind = source.get("type", "github")
    if kind == "github":
        return github_update(package, candidates)
    if kind == "github_advisory":
        return github_update(package, candidates, advisory=True)
    if kind == "readme":
        return readme_update(source)
    if kind == "archive_link":
        return archive_link_update(package)
    if kind == "aminet_successor_advisory":
        return aminet_successor_advisory_update(package)
    if kind == "prerelease_advisory":
        return prerelease_advisory_update(package)
    if kind == "archive_member":
        result = archive_member_update(package, source)
        if "releaseAdvisory" in source:
            advisory = source["releaseAdvisory"]
            mode = advisory.get("type", "lha")
            page = content(advisory.get("sourceUrl", advisory["url"])).decode("utf-8", errors="replace")
            if mode == "lha":
                pattern = r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>'
                versions = []
                for link, label in re.findall(pattern, page, re.IGNORECASE | re.DOTALL):
                    if urljoin(advisory["url"], link) == advisory["archiveUrl"]:
                        text = re.sub(r"<[^>]+>", "", label)
                        versions.extend(re.findall(r"\bVersion\s+(40\.[0-9]+)\b", text, re.IGNORECASE))
            elif mode == "readme":
                header = re.split(r"\r?\n[ \t]*\r?\n", page, maxsplit=1)[0]
                versions = readme_header_values(header, "Version")
                if readme_header_values(header, "Architecture") != [advisory["architecture"]]:
                    raise ValueError("Advisory architecture does not match the configured target.")
            elif mode == "github_testbuild":
                releases = json.loads(page)
                versions = [release["tag_name"] for release in releases
                            if re.fullmatch(r"v13\.0_TestBuild_[0-9]+", release["tag_name"])
                            and not release.get("draft")]
                versions.sort(key=lambda version: int(version.rsplit("_", 1)[1]), reverse=True)
                versions = versions[:1]
            elif mode == "source_version":
                versions = re.findall(r'^#define\s+VERS\s+"([^"]+)"', page, re.MULTILINE)
            else:
                raise ValueError(f"Unknown release advisory type: {mode}")
            if len(versions) != 1:
                raise ValueError("Could not uniquely identify the advisory version.")
            result["releaseAdvisory"] = {"observedVersion": versions[0], **advisory}
            result.setdefault("manualReview", {"url": advisory["url"], "reason": advisory["reason"]})
        return result
    if kind == "manual":
        return {"status": "manual_review", "source": source["url"], "detail": source["reason"]}
    if kind == "bcwb_managed":
        return {"status": "bcwb_managed", "detail": source["reason"]}
    raise ValueError(f"Unknown update source type: {kind}")


def audit_package(package, candidates):
    report = {"pinnedVersion": package["version"], "pinnedArchives": {}}
    for filename, source in package["archives"].items():
        entry = {"url": source["url"], "pinnedSha256": source["sha256"]}
        try:
            current = checksum(content(source["url"]))
            entry["observedSha256"] = current
            entry["status"] = "same_archive" if current == source["sha256"] else "archive_changed"
        except OSError as error:
            entry.update(status="source_unavailable", detail=str(error))
        report["pinnedArchives"][filename] = entry
    try:
        report["discovery"] = discover_update(package, candidates)
    except (OSError, ValueError, KeyError) as error:
        report["discovery"] = {"status": "check_failed", "detail": str(error)}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("fetch-pinned")
    fetch.add_argument("--archives", type=Path, required=True)
    report = commands.add_parser("report")
    report.add_argument("--output", type=Path)
    report.add_argument("--candidates", type=Path)
    report.add_argument("--package", action="append", metavar="ID", help="report on this package ID (repeatable)")
    args = parser.parse_args()
    packages = catalogue()
    try:
        if args.command == "fetch-pinned":
            fetch_pinned(packages, args.archives)
        else:
            if args.package:
                unknown = sorted(set(args.package) - packages.keys())
                if unknown:
                    report.error(f"unknown package ID: {', '.join(unknown)}")
                packages = {key: packages[key] for key in args.package}
            result = {key: audit_package(package, args.candidates) for key, package in packages.items()}
            text = json.dumps(result, indent=2) + "\n"
            if args.output is None:
                print(text, end="")
            else:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(text, encoding="utf-8")
                print(f"Update report: {args.output}")
    except (OSError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
