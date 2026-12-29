import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import amiga_metadata
import apply_update
import bcwb
import package
import update_report


class DiscoveryTests(unittest.TestCase):
    def test_hash_hold_does_not_hide_other_changed_members(self):
        digest = "a" * 64
        hold = {"path": "C/Tool", "sha256": digest, "reason": "Compatibility issue"}
        package = {"holdUpdates": [hold]}
        member = {"path": "C/Tool", "pinnedMemberSha256": "b" * 64,
                  "observedMemberSha256": digest}
        cases = [
            ({"status": "payload_changed", **member}, "held_update"),
            ({"status": "payload_changed", **(member | {"observedMemberSha256": "c" * 64})}, "payload_changed"),
            ({"status": "payload_changed", "members": [member, member | {"path": "C/Other"}]}, "payload_changed"),
            ({"status": "same_payload", **member}, "same_payload"),
        ]
        for result, status in cases:
            with self.subTest(status=status, result=result), patch.object(update_report, "_discover_update", return_value=result):
                self.assertEqual(update_report.discover_update(package, None)["status"], status)

    def test_version_hold_reports_reason_without_hiding_later_releases(self):
        package = update_report.catalogue()["ilbm-datatype"]
        for version, status in (("47.7", "held_update"), ("47.8", "newer_release")):
            with self.subTest(version=version), patch.object(
                    update_report, "content", return_value=f"Version: {version}\n\n".encode()):
                result = bcwb.discover(package)
            self.assertEqual(result["status"], status)
            self.assertEqual(result["observedVersion"], version)
            if status == "held_update":
                self.assertIn("Copper-Demon", result["detail"])
                self.assertNotIn("candidate", result)
                with patch.object(update_report, "content", return_value=b"Version: 47.7\n\n"):
                    with self.assertRaisesRegex(ValueError, "Copper-Demon"):
                        bcwb.available_update(package, None)
            else:
                self.assertIn("candidate", result)

    def test_invalid_hold_fails_before_network_request(self):
        package = {"updates": {"type": "readme", "url": "https://example.invalid"},
                   "holdUpdates": [{"version": "47.7", "reason": ""}]}
        with patch.object(update_report, "content") as fetch:
            result = bcwb.discover(package)
        self.assertEqual(result["status"], "check_failed")
        fetch.assert_not_called()

    def test_check_defaults_to_the_full_catalogue_and_accepts_explicit_packages(self):
        names = list(update_report.catalogue())
        for arguments, expected in (
            ([], names),
            (["amiga-explorer"], ["amiga-explorer"]),
            (["--package", "tar", "--package", "copyicon"], ["tar", "copyicon"]),
        ):
            output = io.StringIO()
            with self.subTest(arguments=arguments), \
                    patch("sys.argv", ["bcwb", "check", "--json", *arguments]), \
                    patch.object(bcwb, "discover", return_value={"status": "same_payload"}), \
                    redirect_stdout(output):
                self.assertEqual(bcwb.main(), 0)
                self.assertEqual(list(json.loads(output.getvalue())), expected)

    def test_one_source_failure_still_reports_entire_catalogue(self):
        def fetch(url):
            if "github.com" in url:
                raise OSError("source temporarily unavailable")
            return b"Version: 999.0\n\nrelease notes"

        output = io.StringIO()
        relevant = {"gamerunwb", "benchtrash", "newmeter", "render", "bcwb-startup"}
        catalog = {key: value for key, value in update_report.catalogue().items() if key in relevant}
        catalog["reference-only"] = {"version": "1.0"}
        with patch.object(update_report, "catalogue", return_value=catalog), \
                patch.object(update_report, "content", side_effect=fetch) as content, redirect_stdout(output):
            status = bcwb.check_updates(argparse.Namespace(packages=[], package=[], json=True))
        report = json.loads(output.getvalue())
        self.assertEqual(status, 1)
        self.assertEqual(set(report), set(catalog))
        self.assertEqual(report["gamerunwb"]["status"], "check_failed")
        self.assertEqual(report["benchtrash"]["status"], "newer_release")
        self.assertEqual(report["newmeter"]["status"], "newer_release")
        self.assertEqual(report["render"]["status"], "check_failed")
        self.assertEqual(report["bcwb-startup"]["status"], "bcwb_managed")
        self.assertEqual(report["reference-only"]["status"], "unconfigured")
        self.assertEqual(content.call_count, 4)

    def test_text_check_prints_the_manual_review_url(self):
        package = {"version": "1.0", "updates": {
            "type": "manual", "url": "https://example.invalid/release", "reason": "Review the release.",
        }}
        output = io.StringIO()
        with patch.object(update_report, "catalogue", return_value={"example": package}), redirect_stdout(output):
            status = bcwb.check_updates(argparse.Namespace(packages=["example"], package=[], json=False))
        self.assertEqual(status, 0)
        self.assertIn(f"Review source: {package['updates']['url']}", output.getvalue())

    def test_pcx_readme_requires_one_matching_version_line(self):
        package = update_report.catalogue()["pcx-datatype"]
        title = b"Short: Pcx.datatype 43.8 for Picture.datatype 43.x\n"
        for readme_title, expected in (
            (title, "newer_release"),
            (title + title, "version_unverified"),
            (b"Short: Pcx.datatype 43.7 for Picture.datatype 43.x\n", "same_version"),
            (b"Short: Tron's PCX DataType 39.8\n", "version_unverified"),
        ):
            with self.subTest(readme_title=readme_title):
                readme = readme_title + b"Architecture: m68k-amigaos\n\n39.7:\n- Older history entry\n"
                with patch.object(update_report, "content", return_value=readme):
                    result = bcwb.discover(package)
                self.assertEqual(result["status"], expected)
                if expected == "newer_release":
                    self.assertEqual(result["observedVersion"], "43.8")
                    self.assertEqual(result["candidate"]["url"], package["updates"]["archiveUrl"])
                else:
                    self.assertNotIn("candidate", result)

    def test_mui_discovery_tracks_only_version_3(self):
        package = update_report.catalogue()["mui"]
        for version, expected in (("3.8", "same_version"), ("3.9", "newer_release"),
                                  ("4.0", "version_unverified"), ("5.0", "version_unverified")):
            with self.subTest(version=version):
                readme = f"Version: {version}\nArchitecture: m68k-amigaos\n\n".encode()
                with patch.object(update_report, "content", return_value=readme):
                    result = bcwb.discover(package)
                self.assertEqual(result["status"], expected)
                self.assertEqual("candidate" in result, expected == "newer_release")

    def test_janoeditor_readme_compares_letter_revisions(self):
        package = update_report.catalogue()["janoeditor"]
        for version, status in (
            ("1.01c", "older_release"),
            ("1.01d", "same_version"),
            ("1.01e", "newer_release"),
            ("1.02", "newer_release"),
            ("1.02beta", "version_unverified"),
        ):
            with self.subTest(version=version, status=status):
                readme = f"Version: {version}\nArchitecture: m68k-amigaos\n\nVersion: 99.0\n".encode()
                with patch.object(update_report, "content", return_value=readme):
                    result = bcwb.discover(package)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["observedVersion"], version)
                if status == "newer_release":
                    self.assertEqual(result["candidate"]["url"], package["updates"]["archiveUrl"])
                else:
                    self.assertNotIn("candidate", result)

    def test_janoeditor_readme_requires_one_matching_architecture_header(self):
        package = update_report.catalogue()["janoeditor"]
        for architecture in ("", "Architecture: ppc-morphos\n",
                             "Architecture: m68k-amigaos\nArchitecture: ppc-morphos\n"):
            with self.subTest(architecture=architecture):
                readme = f"Version: 1.02\n{architecture}\nArchitecture: m68k-amigaos\n".encode()
                with patch.object(update_report, "content", return_value=readme):
                    result = bcwb.discover(package)
                self.assertEqual(result["status"], "version_unverified")
                self.assertNotIn("candidate", result)

    def test_numeric_version_rules_still_reject_letter_revisions(self):
        self.assertEqual(update_report.version_status("1.01", "1.01d"), "version_unverified")


class GithubAdvisoryTests(unittest.TestCase):
    def test_selects_exact_os3_stable_asset_without_candidate_download(self):
        package = {"version": "3.8", "updates": {
            "type": "github_advisory", "repository": "amiga-mui/muidev",
            "comparisonVersion": "3.8", "tagPattern": r"MUI-(?P<version>[0-9]+\.[0-9]+)-[0-9]{8}",
            "assetPattern": r"MUI-5\.0-20210831-os3\.lha",
            "reason": "Check MUI core and local class compatibility.",
        }}
        response = {
            "tag_name": "MUI-5.0-20210831", "html_url": "https://github.com/amiga-mui/muidev/releases/tag/MUI-5.0-20210831",
            "assets": [
                {"name": "MUI-5.0-20210831-os3-debug.lha", "browser_download_url": "https://example.invalid/debug"},
                {"name": "MUI-5.0-20210831-os3-contrib.lha", "browser_download_url": "https://example.invalid/contrib"},
                {"name": "MUI-5.0-20210831-os4.lha", "browser_download_url": "https://example.invalid/os4"},
                {"name": "MUI-5.0-20210831-os3.lha", "browser_download_url": "https://example.invalid/os3", "digest": "sha256:abc"},
            ],
        }
        candidates = Path("should-not-be-created")
        with patch.object(update_report, "content", return_value=json.dumps(response).encode()) as fetch:
            result = update_report.discover_update(package, candidates)
        fetch.assert_called_once_with("https://api.github.com/repos/amiga-mui/muidev/releases/latest")
        self.assertEqual(result["status"], "release_advisory")
        self.assertEqual(result["observedVersion"], "5.0")
        self.assertEqual(result["releaseTag"], "MUI-5.0-20210831")
        self.assertEqual(result["release"], response["html_url"])
        self.assertEqual(result["advisoryAsset"]["filename"], "MUI-5.0-20210831-os3.lha")
        self.assertEqual(result["advisoryAsset"]["url"], "https://example.invalid/os3")
        self.assertIn("manualReview", result)
        self.assertNotIn("candidate", result)

    def test_same_or_older_advisory_versions_keep_version_status(self):
        package = {"version": "3.8", "updates": {
            "type": "github_advisory", "repository": "amiga-mui/muidev",
            "comparisonVersion": "3.8", "tagPattern": r"MUI-(?P<version>[0-9]+\.[0-9]+)-[0-9]{8}",
            "assetPattern": r"MUI-.*-os3\.lha", "reason": "Review compatibility.",
        }}
        for version, expected in (("3.8", "same_version"), ("3.7", "older_release")):
            response = {"tag_name": f"MUI-{version}-20210831", "html_url": "https://example.invalid/release",
                        "assets": [{"name": "MUI-x-os3.lha", "browser_download_url": "https://example.invalid/a"}]}
            with self.subTest(version=version), patch.object(update_report, "content", return_value=json.dumps(response).encode()):
                result = update_report.discover_update(package, None)
            self.assertEqual(result["status"], expected)
            self.assertNotIn("advisoryAsset", result)
            self.assertNotIn("candidate", result)


class ArchiveLinkDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.package = {"version": "18.9", "updates": {
            "type": "archive_link", "url": "https://whdload.de/whdload/",
            "assetPattern": r"WHDLoad_(?P<version>[0-9]+(?:\.[0-9]+)+)_usr\.lzx",
        }}

    def test_selects_unique_user_archive_for_discovery(self):
        listing = b"""
          <a href="WHDLoad_20.1_dev.lzx">developer</a>
          <a href="WHDLoad_usr.lha">unversioned</a>
          <a href="WHDLoad_20.1_usr.lzx">user</a>
          <a href="WHDLoad_20.1_usr.lzx">duplicate link</a>
          <a href="https://other.invalid/WHDLoad_99.1_usr.lzx">external</a>
        """
        with patch.object(update_report, "content", return_value=listing) as fetch:
            result = update_report.discover_update(self.package, None)
        fetch.assert_called_once_with("https://whdload.de/whdload/")
        self.assertEqual(result["status"], "newer_release")
        self.assertEqual(result["observedVersion"], "20.1")
        self.assertEqual(result["candidate"]["url"], "https://whdload.de/whdload/WHDLoad_20.1_usr.lzx")

    def test_leaves_multiple_match_or_missing_listing_for_review(self):
        for listing, expected in (
            (b'<a href="WHDLoad_20.1_usr.lzx">a</a><a href="WHDLoad_20.2_usr.lzx">b</a>',
             "candidate_asset_ambiguous"),
            (b'<a href="WHDLoad_usr.lha">unversioned</a>', "version_unverified"),
        ):
            with self.subTest(expected=expected), patch.object(update_report, "content", return_value=listing):
                result = update_report.discover_update(self.package, None)
            self.assertEqual(result["status"], expected)
            self.assertNotIn("candidate", result)


    def test_requires_named_version_capture(self):
        self.package["updates"]["assetPattern"] = r"WHDLoad_[0-9.]+_usr\.lzx"
        with patch.object(update_report, "content") as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_not_called()
        self.assertEqual(result["status"], "check_failed")
        self.assertIn("named version group", result["detail"])


class AminetSuccessorAdvisoryTests(unittest.TestCase):
    package = {"name": "NewMode", "version": "3.9", "updates": {
        "type": "aminet_successor_advisory", "url": "https://ftp.fau.de/aminet/util/cdity/",
        "baselineArchive": "util/cdity/NewMode_V39.lha",
        "archivePattern": r"NewMode_V[0-9]+\.lha",
        "architecture": "m68k-amigaos", "authorPattern": r"Andreas Linnemann",
        "reason": "Check the classic m68k executable and compatibility.",
    }}

    def test_requires_exact_replaces_architecture_and_author(self):
        urls = {
            "https://ftp.fau.de/aminet/util/cdity/": b"""
              <a href="NewMode_V39.lha">baseline</a>
              <a href="NewMode_V40.lha">valid</a>
              <a href="NewMode_V41.lha">wrong architecture</a>
              <a href="NewMode_V42.lha">wrong author</a>
              <a href="NewMode_V38.lha">wrong replacement</a>
              <a href="NewMode_FR.lha">translation</a>
              <a href="https://other.invalid/aminet/util/cdity/NewMode_V43.lha">external</a>
              <a href="../misc/NewMode_V44.lha">different directory</a>
            """,
            "https://ftp.fau.de/aminet/util/cdity/NewMode_V40.readme":
                b"Author: Andreas Linnemann <a@example.invalid>\nReplaces: util/cdity/NewMode_V39.lha\nArchitecture: m68k-amigaos >= 2.0.4\n\nRelease\n",
            "https://ftp.fau.de/aminet/util/cdity/NewMode_V41.readme":
                b"Author: Andreas Linnemann\nReplaces: util/cdity/NewMode_V39.lha\nArchitecture: ppc-morphos\n\nRelease\n",
            "https://ftp.fau.de/aminet/util/cdity/NewMode_V42.readme":
                b"Author: Someone Else\nReplaces: util/cdity/NewMode_V39.lha\nArchitecture: m68k-amigaos\n\nRelease\n",
            "https://ftp.fau.de/aminet/util/cdity/NewMode_V38.readme":
                b"Author: Andreas Linnemann\nReplaces: util/cdity/NewMode_V37.lha\nArchitecture: m68k-amigaos\n\nRelease\n",
        }
        with patch.object(update_report, "content", side_effect=lambda url: urls[url]) as fetch:
            result = update_report.discover_update(self.package, None)
        self.assertEqual(fetch.call_count, 5)
        self.assertNotIn("https://ftp.fau.de/aminet/util/cdity/NewMode_FR.readme",
                         [call.args[0] for call in fetch.call_args_list])
        self.assertEqual(result["status"], "release_advisory")
        self.assertEqual([item["filename"] for item in result["advisoryArchives"]], ["NewMode_V40.lha"])
        self.assertIn("NewMode_V40.lha", result["detail"])
        self.assertNotIn("observedVersion", result)
        self.assertIn("manualReview", result)
        self.assertNotIn("candidate", result)

    def test_no_matching_replaces_is_no_verified_successor(self):
        urls = {
            "https://ftp.fau.de/aminet/util/cdity/": b'<a href="NewMode_V38.lha">old</a>',
            "https://ftp.fau.de/aminet/util/cdity/NewMode_V38.readme":
                b"Author: Andreas Linnemann\nReplaces: util/cdity/NewMode_V37.lha\nArchitecture: m68k-amigaos\n\n",
        }
        with patch.object(update_report, "content", side_effect=lambda url: urls[url]):
            result = update_report.discover_update(self.package, None)
        self.assertEqual(result["status"], "no_verified_successor")
        self.assertNotIn("advisoryArchives", result)

    def test_unavailable_candidate_readme_is_not_reported_as_no_successor(self):
        with patch.object(update_report, "content", side_effect=[
            b'<a href="NewMode_V40.lha">new</a>', subprocess.CalledProcessError(22, "curl.exe")
        ]):
            result = update_report.discover_update(self.package, None)
        self.assertEqual(result["status"], "check_failed")
        self.assertIn("NewMode_V40.readme", result["detail"])


class PrereleaseAdvisoryTests(unittest.TestCase):
    def test_selects_highest_prerelease_as_advisory_only(self):
        package = update_report.catalogue()["directory-opus"]
        package["version"] = "4.16"
        listing = b'<a href="DOpus417pre19.lzx">a</a><a href="DOpus417pre21.lzx">b</a><a href="DOpus417pre20.lzx">c</a>'
        with patch.object(update_report, "content", return_value=listing):
            result = update_report.discover_update(package, None)
        self.assertEqual(result["status"], "prerelease_available")
        self.assertEqual(result["observedVersion"], "4.17 pre21")
        self.assertEqual(result["advisoryUrl"], "https://dopus.amigaworld.de/DOpus417pre21.lzx")
        self.assertIn("manualReview", result)
        self.assertNotIn("candidate", result)
        self.assertNotIn("newer_release", result.values())

    def test_ignores_external_and_incorrect_links(self):
        package = update_report.catalogue()["directory-opus"]
        listing = b'<a href="https://other.invalid/DOpus499pre1.lzx">x</a><a href="DOpus417pre21.zip">z</a>'
        with patch.object(update_report, "content", return_value=listing):
            result = update_report.discover_update(package, None)
        self.assertEqual(result["status"], "version_unverified")
        self.assertNotIn("candidate", result)

    def test_ambiguous_highest_and_stale_beta(self):
        package = update_report.catalogue()["directory-opus"]
        package["version"] = "4.16"
        for listing, expected in (
            (b'<a href="DOpus417pre21.lzx">a</a><a href="./DOpus417pre21.lzx?mirror=1">b</a>', "candidate_asset_ambiguous"),
            (b'<a href="DOpus416pre99.lzx">old</a>', "no_newer_prerelease"),
        ):
            with patch.object(update_report, "content", return_value=listing):
                result = update_report.discover_update(package, None)
            self.assertEqual(result["status"], expected)
            self.assertNotIn("candidate", result)

    def test_pinned_prerelease_compares_revision_and_minor_version(self):
        package = update_report.catalogue()["directory-opus"]
        package["version"] = "4.17pre21"
        for filename, expected in (("DOpus417pre20.lzx", "no_newer_prerelease"),
                                   ("DOpus417pre21.lzx", "no_newer_prerelease"),
                                   ("DOpus417pre22.lzx", "prerelease_available"),
                                   ("DOpus418pre1.lzx", "prerelease_available")):
            with self.subTest(filename=filename), patch.object(update_report, "content", return_value=f'<a href="{filename}">x</a>'.encode()):
                result = update_report.discover_update(package, None)
            self.assertEqual(result["status"], expected)


class ArchiveMemberDiscoveryTests(unittest.TestCase):
    member = "Demo/Tool"
    url = "https://example.invalid/demo.zip"

    def setUp(self):
        self.payload = b"shipped executable"
        self.pinned = self.archive({self.member: self.payload})
        self.package = {
            "archives": {"demo.zip": {
                "url": self.url, "sha256": update_report.checksum(self.pinned), "extractor": "7zip",
            }},
            "files": [{
                "path": "C/Tool", "source": self.member, "archive": "demo.zip",
                "sha256": update_report.checksum(self.payload),
            }],
            "updates": {
                "type": "archive_member", "path": "C/Tool",
                "url": "https://example.invalid/README", "reason": "Verify the Amiga build.",
            },
        }

    @staticmethod
    def archive(members):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            for name, content in members.items():
                archive.writestr(name, content)
        return stream.getvalue()

    def check_archive(self, data):
        with patch.object(update_report, "content", return_value=data) as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_called_once_with(self.url)
        return result

    def test_simplefind_monitors_its_pinned_update_archive(self):
        package = update_report.catalogue()["simplefind"]
        member = "SimpleFindUpd/SimpleFind"
        data = self.archive({member: b"installed update"})
        package["archives"]["simplefindupd.lha"]["sha256"] = update_report.checksum(data)
        entry = next(item for item in package["files"] if item["path"] == "Programs/SimpleFind/SimpleFind")
        entry["sha256"] = update_report.checksum(b"installed update")
        with patch.object(update_report, "content", return_value=data) as fetch:
            result = bcwb.discover(package)
        self.assertEqual(result["status"], "same_payload")
        fetch.assert_called_once_with(package["archives"]["simplefindupd.lha"]["url"])

    def test_fblit_uses_the_mirror_for_both_runtime_members(self):
        package = update_report.catalogue()["fblit"]
        members = {entry["source"]: entry["path"].encode() for entry in package["files"]
                   if entry["path"] in package["updates"]["paths"]}
        data = self.archive(members)
        package["archives"]["fblit.lha"].update(sha256=update_report.checksum(data), extractor="7zip")
        for entry in package["files"]:
            if entry["source"] in members:
                entry["sha256"] = update_report.checksum(members[entry["source"]])
        with patch.object(update_report, "content", return_value=data) as fetch:
            result = bcwb.discover(package)
        self.assertEqual(result["status"], "same_payload")
        self.assertEqual({member["path"] for member in result["members"]}, {"C/FBlit", "Libs/fblit.library"})
        fetch.assert_called_once_with("https://ftp.fau.de/aminet/util/boot/fblit.lha")

    def test_mpega_readme_accepts_current_header_and_rejects_other_architecture(self):
        package = update_report.catalogue()["mpega"]
        for arch, status in (("m68k-amigaos >= 2.0.4", "same_version"),
                             ("ppc-amigaos", "version_unverified")):
            page = f"Version: 3.2\nArchitecture: {arch}\n\n".encode()
            with self.subTest(arch=arch), \
                    patch.object(update_report, "content", return_value=page):
                result = bcwb.discover(package)
            self.assertEqual(result["status"], status)
            if status == "same_version":
                self.assertEqual(result["observedVersion"], "3.2")

    def test_pinned_archive_confirms_member(self):
        result = self.check_archive(self.pinned)
        self.assertEqual(result["status"], "same_payload")
        self.assertFalse(result["archiveChanged"])
        self.assertEqual(result["observedMemberSha256"], update_report.checksum(self.payload))

    def test_release_advisory_surfaces_version_and_rejects_ambiguous_page(self):
        source = self.package["updates"]
        source["releaseAdvisory"] = {
            "url": "https://example.invalid/releases/",
            "archiveUrl": "https://example.invalid/releases/Lha_40.lha",
            "reason": "Review compatibility.",
        }
        anchor = b'<a href="Lha_40.lha"><b>Version</b> <b>40.68</b></a>'
        for page, status in ((anchor, "same_payload"), (anchor + anchor, "check_failed"),
                             (b"<p>Unavailable</p>", "check_failed")):
            with self.subTest(page=page), patch.object(update_report, "content", side_effect=[self.pinned, page]):
                result = bcwb.discover(self.package)
            self.assertEqual(result["status"], status)
            if status == "same_payload":
                self.assertEqual(result["releaseAdvisory"]["observedVersion"], "40.68")
                self.assertNotIn("candidate", result)

    def test_additional_advisory_sources_preserve_primary_result(self):
        examples = (
            ({"type": "readme", "architecture": "m68k-amigaos"},
             b"Version: 2.32\nArchitecture: m68k-amigaos\n\n", "2.32"),
            ({"type": "github_testbuild"},
             b'[{"tag_name":"v13.0_TestBuild_9"},{"tag_name":"v13.0_TestBuild_10"}]',
             "v13.0_TestBuild_10"),
            ({"type": "source_version"}, b'#define VERS "VX 2.0 BETA 5"\n', "VX 2.0 BETA 5"),
        )
        for config, page, version in examples:
            with self.subTest(version=version):
                self.package["updates"]["releaseAdvisory"] = config | {
                    "url": "https://example.invalid/advisory", "reason": "Review compatibility.",
                }
                with patch.object(update_report, "content", side_effect=[self.pinned, page]):
                    result = bcwb.discover(self.package)
                self.assertEqual(result["status"], "same_payload")
                self.assertEqual(result["releaseAdvisory"]["observedVersion"], version)
                self.assertNotIn("candidate", result)

    def test_advisory_rejects_unexpected_architecture(self):
        self.package["updates"]["releaseAdvisory"] = {
            "type": "readme", "url": "https://example.invalid/advisory",
            "architecture": "m68k-amigaos", "reason": "Review.",
        }
        with patch.object(update_report, "content", side_effect=[
                self.pinned, b"Version: 2.32\nArchitecture: ppc-amigaos\n\n"]):
            self.assertEqual(bcwb.discover(self.package)["status"], "check_failed")

    def test_archive_url_override_selects_monitoring_mirror(self):
        mirror = "https://mirror.invalid/demo.zip"
        self.package["updates"]["archiveUrl"] = mirror
        with patch.object(update_report, "content", return_value=self.pinned) as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_called_once_with(mirror)
        self.assertEqual(result["source"], mirror)
        self.assertEqual(result["status"], "same_payload")

    def test_member_source_override_reads_relocated_member_with_unchanged_root(self):
        self.package["updates"]["memberSources"] = {"C/Tool": {"archive": "demo.zip", "source": "New/Tool"}}
        relocated = self.archive({"New/Tool": b"new payload"})
        self.package["archives"]["demo.zip"]["sha256"] = update_report.checksum(relocated)
        with patch.object(update_report, "content", return_value=relocated):
            result = bcwb.discover(self.package)
        self.assertEqual(result["status"], "payload_changed")
        self.assertEqual(result["observedMemberSha256"], update_report.checksum(b"new payload"))

    def test_upstream_reference_identifies_expected_local_patch(self):
        upstream = b"upstream executable"
        upstream_hash = update_report.checksum(upstream)
        self.package["updates"]["memberSources"] = {
            "C/Tool": {"archive": "demo.zip", "source": "New/Tool", "upstreamSha256": upstream_hash}
        }
        live = self.archive({"New/Tool": upstream})
        self.package["archives"]["demo.zip"]["sha256"] = update_report.checksum(live)
        with patch.object(update_report, "content", return_value=live):
            result = bcwb.discover(self.package)
        self.assertEqual(result["status"], "same_upstream")
        self.assertEqual(result["pinnedMemberSha256"], update_report.checksum(self.payload))
        self.assertEqual(result["upstreamMemberSha256"], upstream_hash)
        self.assertEqual(result["observedMemberSha256"], upstream_hash)

    def test_upstream_reference_change_requires_manual_review(self):
        upstream = b"upstream executable"
        upstream_hash = update_report.checksum(upstream)
        self.package["updates"]["memberSources"] = {
            "C/Tool": {"archive": "demo.zip", "source": "New/Tool", "upstreamSha256": upstream_hash}
        }
        live = self.archive({"New/Tool": b"later upstream executable"})
        self.package["archives"]["demo.zip"]["sha256"] = update_report.checksum(live)
        with patch.object(update_report, "content", return_value=live):
            result = bcwb.discover(self.package)
        self.assertEqual(result["status"], "payload_changed")
        self.assertEqual(result["upstreamMemberSha256"], upstream_hash)
        self.assertIn("Upstream file content differs", result["detail"])
        self.assertEqual(result["manualReview"]["url"], self.package["updates"]["url"])

    def test_monitor_only_archive_checks_local_member_without_build_pin(self):
        self.package["archives"] = {}
        self.package["updates"]["memberSources"] = {"C/Tool": {"archive": "monitor.zip", "source": "IconLib/Libs/icon.library"}}
        self.package["updates"]["monitorArchives"] = {"monitor.zip": {"url": "https://example.invalid/iconlib", "extractor": "7zip"}}
        monitored = self.archive({"IconLib/Libs/icon.library": b"candidate"})
        with patch.object(update_report, "content", return_value=monitored):
            result = bcwb.discover(self.package)
        self.assertEqual(result["status"], "payload_changed")
        self.assertIsNone(result["pinnedArchiveSha256"])

    def test_multiple_roots_compare_members_independently(self):
        left, right = "left.zip", "right.zip"
        self.package["archives"][left] = {"url": "https://example.invalid/left", "sha256": update_report.checksum(self.pinned), "extractor": "7zip"}
        self.package["archives"][right] = {"url": "https://example.invalid/right", "sha256": update_report.checksum(self.pinned), "extractor": "7zip"}
        self.package["files"].append({"path": "C/Other", "source": "Demo/Other", "archive": right, "sha256": update_report.checksum(b"other")})
        self.package["files"][0]["archive"] = left
        self.package["updates"].pop("path")
        self.package["updates"]["paths"] = ["C/Tool", "C/Other"]
        left_live = self.archive({self.member: b"updated"})
        right_live = self.archive({"Demo/Other": b"other"})
        urls = {"https://example.invalid/left": left_live, "https://example.invalid/right": right_live}
        with patch.object(update_report, "content", side_effect=lambda url: urls[url]) as fetch:
            result = bcwb.discover(self.package)
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(result["status"], "payload_changed")
        self.assertEqual(len(result["archives"]), 2)

    def test_repack_with_identical_member_confirms_member(self):
        result = self.check_archive(self.archive({self.member: self.payload, "SomeoneElse": b"changed"}))
        self.assertEqual(result["status"], "same_payload")
        self.assertTrue(result["archiveChanged"])
        self.assertEqual(result["observedMemberSha256"], update_report.checksum(self.payload))
        self.assertNotIn("manualReview", result)

    def test_exact_member_with_apostrophes(self):
        member = "HighGFX'n'more/HighGFX"
        self.package["files"][0]["source"] = member
        result = self.check_archive(self.archive({member: self.payload}))
        self.assertEqual(result["status"], "same_payload")
        self.assertEqual(result["member"], member)

    def test_ascii_member_allows_archive_member_encoding_for_changed_container(self):
        self.package["archives"]["demo.zip"]["memberEncoding"] = "latin-1"
        repacked = self.archive({self.member: self.payload, "other": b"changed container"})
        result = self.check_archive(repacked)
        self.assertEqual(result["status"], "same_payload")
        self.assertTrue(result["archiveChanged"])

    def test_non_ascii_member_with_archive_encoding_stays_guarded(self):
        self.package["archives"]["demo.zip"]["memberEncoding"] = "latin-1"
        self.package["files"][0]["source"] = "Demo/Toolé"
        self.package["files"][0]["sha256"] = update_report.checksum(self.payload)
        with patch.object(update_report, "content") as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_not_called()
        self.assertEqual(result["status"], "check_failed")
        self.assertIn("Non-ASCII monitored member", result["detail"])

    def test_non_ascii_nested_child_source_is_guarded_before_network_access(self):
        self.package["archives"]["demo.zip"]["memberEncoding"] = "latin-1"
        self.package["nestedArchives"] = {
            "child.lha": {
                "archive": "demo.zip", "source": "Bundles/Childé.lha",
                "sha256": update_report.checksum(b"child archive"), "extractor": "7zip",
            }
        }
        self.package["files"][0]["archive"] = "child.lha"
        self.package["files"][0]["source"] = "Demo/Tool"
        with patch.object(update_report, "content") as fetch:
            result = bcwb.discover(self.package)
        fetch.assert_not_called()
        self.assertEqual(result["status"], "check_failed")
        self.assertIn("Childé.lha", result["detail"])

    def test_changed_member_requests_review(self):
        changed = b"changed executable"
        result = self.check_archive(self.archive({self.member: changed}))
        self.assertEqual(result["status"], "payload_changed")
        self.assertEqual(result["observedMemberSha256"], update_report.checksum(changed))
        self.assertEqual(result["manualReview"]["url"], self.package["updates"]["url"])
        self.assertNotIn("candidate", result)

    def test_7zip_reads_literal_brackets_in_member_path(self):
        member = "Demo [Installer]/Tool"
        self.package["files"][0]["source"] = member
        data = self.archive({member: self.payload, "Demo I/Tool": b"similar name"})
        result = self.check_archive(data)
        self.assertEqual(result["status"], "same_payload")
        self.assertEqual(result["observedMemberSha256"], update_report.checksum(self.payload))

    def test_missing_ambiguous_or_unreadable_member_fails_the_check(self):
        for data, reason in (
            (self.archive({"SomethingElse": self.payload}), "Missing exact"),
            (self.archive({self.member + "/": b"", self.member + "/child": self.payload}), "Missing exact"),
            (self.archive({self.member: self.payload, self.member.lower(): self.payload}), "Ambiguous"),
            (b"not an archive", "Could not read"),
        ):
            with self.subTest(reason=reason):
                result = self.check_archive(data)
                self.assertEqual(result["status"], "check_failed")
                self.assertIn(reason, result["detail"])

    def test_sds_self_extractor_checks_original_member_without_running_archive(self):
        manifest = update_report.catalogue()["dms"]
        upstream = b"original executable with binary newline\x0a"
        manifest["updates"]["memberSources"]["C/DMS"]["upstreamSha256"] = update_report.checksum(upstream)
        listing = {
            "lsarFormatName": "SDS Software SFX",
            "lsarContents": [{"XADFileName": "DMS", "XADIndex": 4}],
        }

        def run(command, **kwargs):
            if command[0] == "lsar":
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps(listing).encode())
            self.assertEqual(command[0], "unar")
            self.assertEqual(command[-1], "4")
            (Path(command[command.index("-o") + 1]) / "DMS").write_bytes(upstream)
            return subprocess.CompletedProcess(command, 0)

        with patch.object(update_report, "content", return_value=b"SDS self-extractor"), \
                patch.object(package.shutil, "which", side_effect=lambda name: name), \
                patch.object(package.subprocess, "run", side_effect=run) as invoke:
            result = bcwb.discover(manifest)
            self.assertEqual(result["status"], "same_upstream")
            self.assertEqual(result["observedMemberSha256"], update_report.checksum(upstream))
            self.assertEqual(result["pinnedMemberSha256"], manifest["files"][0]["sha256"])
            self.assertEqual(invoke.call_count, 2)

            listing["lsarContents"].append({"XADFileName": "dms", "XADIndex": 5})
            result = bcwb.discover(manifest)
            self.assertEqual(result["status"], "check_failed")
            self.assertIn("Ambiguous", result["detail"])
            self.assertEqual(invoke.call_count, 3)

    def test_amiga_explorer_repack_with_pinned_cabinet(self):
        package, cabinet = self.amiga_explorer_fixture()
        installer = self.archive({"aesetup-x86.msi": self.archive({"Data1.cab": cabinet, "notes": b"changed"})})
        with patch.object(update_report, "content", return_value=installer) as fetch, \
                patch.object(update_report, "read_monitored_member", wraps=update_report.read_monitored_member) as read:
            result = bcwb.discover(package)
        fetch.assert_called_once_with(package["archives"]["amiga-explorer-10-setup.exe"]["url"])
        self.assertEqual(result["status"], "same_payload")
        self.assertTrue(result["archiveChanged"])
        self.assertEqual([call.args[-1] for call in read.call_args_list], ["aesetup-x86.msi", "Data1.cab"])
        self.assertEqual(len(result["members"]), 2)

    def test_amiga_explorer_reports_only_changed_file_inside_changed_cabinet(self):
        package, _ = self.amiga_explorer_fixture()
        cabinet = self.archive({"AExplorer": b"shipped server", "Setup.rexx": b"changed bootstrap"})
        installer = self.archive({"aesetup-x86.msi": self.archive({"Data1.cab": cabinet})})
        with patch.object(update_report, "content", return_value=installer):
            result = bcwb.discover(package)
        self.assertEqual(result["status"], "payload_changed")
        self.assertIn("Setup.rexx", result["detail"])
        self.assertNotIn("AExplorer", result["detail"])
        self.assertNotIn("candidate", result)
        server, bootstrap = result["members"]
        self.assertEqual(server["observedMemberSha256"], server["pinnedMemberSha256"])
        self.assertEqual(bootstrap["observedMemberSha256"], update_report.checksum(b"changed bootstrap"))

    def amiga_explorer_fixture(self):
        package = update_report.catalogue()["amiga-explorer"]
        payload = {"AExplorer": b"shipped server", "Setup.rexx": b"shipped bootstrap"}
        cabinet = self.archive(payload)
        msi = self.archive({"Data1.cab": cabinet})
        installer = self.archive({"aesetup-x86.msi": msi})
        package["archives"]["amiga-explorer-10-setup.exe"]["sha256"] = update_report.checksum(installer)
        package["nestedArchives"]["aesetup-x86.msi"]["sha256"] = update_report.checksum(msi)
        package["nestedArchives"]["Data1.cab"]["sha256"] = update_report.checksum(cabinet)
        for entry in package["files"]:
            if entry.get("archive") == "Data1.cab":
                entry["sha256"] = update_report.checksum(payload[entry["source"]])
        return package, cabinet


class PreparationTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package = {
            "version": "1.0", "archives": {"old.zip": {"url": "old", "sha256": "old", "extractor": "7zip"}},
            "files": [
                {"path": "Libs/demo.library", "source": "Libs/demo.library", "archive": "old.zip",
                 "protection": 2, "comment": "Original comment", "sha256": "old"},
                {"path": "Libs/demo.info", "source": "src/demo.info", "sha256": "keep",
                 "protection": 2, "comment": ""},
            ],
        }
        stream = io.BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("Libs/demo.library", b"new executable")
        self.data = stream.getvalue()
        self.asset = {"filename": "new.zip", "url": "asset", "publisherDigest": "sha256:" + update_report.checksum(self.data)}

    def test_preserves_local_files_and_reuses_exact_member(self):
        flags = {"libs/demo.library": {"mask": 2, "comment": "Archive comment", "origin": "amiga"}}
        with patch.object(update_report, "content", return_value=self.data), \
                patch.object(amiga_metadata, "archive_flags", return_value=flags):
            candidate = bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
        self.assertEqual(candidate["version"], "1.1")
        self.assertEqual(candidate["files"][1], self.package["files"][1])
        self.assertEqual(candidate["files"][0], self.package["files"][0] | {
            "archive": "new.zip", "sha256": update_report.checksum(b"new executable"),
            "comment": "Archive comment",
        })
        self.assertEqual(self.package["files"][0]["archive"], "old.zip")

    def test_publisher_digest_mismatch_stops_before_extraction(self):
        self.asset["publisherDigest"] = "sha256:" + "0" * 64
        with patch.object(update_report, "content", return_value=self.data), self.assertRaisesRegex(
            ValueError, "Publisher digest mismatch"
        ):
            bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
        self.assertFalse((self.root / "archives").exists())

    def test_missing_and_ambiguous_mappings_stop_before_extraction(self):
        for listed, expected in (([], "Missing exact"),
                                 (["Libs/demo.library", "libs/demo.library"], "Ambiguous")):
            with self.subTest(listed=listed), patch.object(update_report, "content", return_value=self.data), \
                    patch.object(bcwb, "archive_members", return_value=listed), \
                    patch.object(bcwb, "extract_archive") as extract, self.assertRaisesRegex(ValueError, expected):
                bcwb.automatic_manifest(self.package, "1.1", self.asset, self.root / "archives", self.root)
            extract.assert_not_called()


class EvidenceTests(unittest.TestCase):
    def test_requires_a_version_for_multiple_proposals(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for version in ("1.80", "1.81"):
                path = root / "benchtrash" / version
                path.mkdir(parents=True)
                (path / "run.json").touch()
            with self.assertRaisesRegex(ValueError, "benchtrash@1.80, benchtrash@1.81"):
                bcwb.find_run(argparse.Namespace(package="benchtrash", run=None), {"runs": root})
            selected = bcwb.find_run(argparse.Namespace(package="benchtrash@1.80", run=None), {"runs": root})
            self.assertEqual(selected, root / "benchtrash/1.80")

    def test_edited_runtime_evidence_blocks_application(self):
        with TemporaryDirectory() as temp:
            run = Path(temp)
            installed, runtime = run / "installed.hdf", run / "runtime.md"
            installed.write_bytes(b"disk")
            runtime.write_bytes(b"original notes")
            report = {"stockImage": {"sha256": "base", "volume": "OS3.2"}}
            record = {"proposalSha256": "proposal"}
            bcwb.write_json(run / "verification.json", report | {
                "status": "matched", **record,
                "installed": str(installed), "installedSha256": bcwb.sha256(installed),
                "runtime": str(runtime), "runtimeSha256": bcwb.sha256(runtime),
            })
            runtime.write_bytes(b"edited notes")
            with patch.object(bcwb, "reviewed_run", return_value=(run, record, {}, report, {}, {})), \
                    patch.object(bcwb, "promote") as promote, self.assertRaisesRegex(ValueError, "stale"):
                bcwb.apply_update(argparse.Namespace(), {})
            promote.assert_not_called()


class PromotionTests(unittest.TestCase):
    def test_build_failure_preserves_current_checkout(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            repo, run = root / "repo", root / "run"
            repo.mkdir()
            run.mkdir()

            def git(*args, repo=repo, **kwargs):
                return git_original(*args, repo=repo, **kwargs)

            git_original = apply_update.git
            git("init", "-b", "main")
            (repo / "tracked").write_bytes(b"untouched")
            git("add", "tracked")
            git("-c", "user.name=Test", "-c", "user.email=fixture@example.invalid",
                "-c", "core.hooksPath=" + str(root / "absent-hooks"), "commit", "-m", "fixture")
            head = git("rev-parse", "HEAD").stdout.decode().strip()

            with patch.object(apply_update, "git", side_effect=git), \
                    patch.object(apply_update, "build_patch", side_effect=subprocess.CalledProcessError(1, "build")), \
                    self.assertRaises(subprocess.CalledProcessError):
                apply_update.promote("fixture", {"version": "1.1"}, {}, run, None, None, "update/fixture",
                                     "fixture", head, {})
            self.assertEqual(git("symbolic-ref", "--short", "HEAD").stdout.strip(), b"main")
            self.assertEqual(git("status", "--porcelain").stdout, b"")
            self.assertEqual(git("branch", "--list", "update/fixture").stdout, b"")
            self.assertEqual((repo / "tracked").read_bytes(), b"untouched")
            self.assertFalse((run / "build").exists())
            self.assertEqual(git("worktree", "list", "--porcelain").stdout.count(b"worktree "), 1)

    def test_development_zip_rejects_an_extra_change(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            baseline, candidate = root / "before.zip", root / "after.zip"
            for path, first, second in ((baseline, b"old", b"keep"), (candidate, b"new", b"unexpected")):
                with ZipFile(path, "w") as archive:
                    archive.writestr("first", first)
                    archive.writestr("second", second)
            with self.assertRaisesRegex(ValueError, "second"):
                apply_update.verify_zip_delta(baseline, candidate, {"first": update_report.checksum(b"new")})


if __name__ == "__main__":
    unittest.main()
