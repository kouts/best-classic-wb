# BestClassicWB stable release runbook

Use this procedure for an ordinary stable release. Steps 1–4 end with local
assets staged for review. Pushing to `main` triggers publication.

## 1. Pin the version and inputs

BCWB 2.5.0 is the first updater baseline. A normal release carries one update
from the immediately preceding stable release. Use `--fresh` only for an
explicitly approved fresh-install boundary. It retains catalogue history and
ships no incoming LHA. Reserve `--baseline` for the first supported release.

Use a clean source checkout with complete stable tag history and the Linux
release toolchain. Use the Node version in `.nvmrc`, locked pnpm dependencies,
Python 3.12 or newer with `tools/package-requirements.txt`, Make, a host C
compiler, Docker, the locally available image pinned in `native/BCWBUpdate/gcc-image`
and host libarchive. Set `BCWB_LIBARCHIVE` if the loader cannot find it.
Set `BCWB_PYTHON` to the Python environment's interpreter if it lives outside
`tmp/package-venv`. Put the project archive tools on PATH, including the
`7z.exe` and `tar.exe` names used in the test suite. Use the GitHub CLI
for the read-only release checks below.

Run from the repository root in a dedicated Bash session. Confirm the
commits since the previous tag are intended for this release. If the
version command reports that no stable release is due, stop. Keep the
release-bearing commits, stable tags and build inputs fixed through staging.

```bash
set -euo pipefail
test -z "$(git status --porcelain --untracked-files=all)"
test "$(git rev-parse --is-shallow-repository)" = false
git fetch origin main --tags
git merge-base --is-ancestor origin/main HEAD
git log --oneline origin/main..HEAD
pnpm install --frozen-lockfile --ignore-scripts
py=${BCWB_PYTHON:-"$PWD/tmp/package-venv/bin/python"}
commit=$(git rev-parse HEAD)
version=$(node tools/release_asset.mjs version)

mkdir -p tmp
work=$(mktemp -d "$PWD/tmp/release-$version.XXXXXXXX")
printf 'Release workspace %s\n' "$work"
review="$work/review"
mkdir -p "$review/tested"
printf '%s\n' "$commit" > "$work/commit"
printf '%s\n' "$version" > "$work/version"
node tools/release_asset.mjs notes "$work/notes.md"

make -C native/BCWBUpdate check BUILD_DIR="$work/native"
node --test tools/test_release_asset.mjs
"$py" -B -m unittest discover -s tools
```

Check the inventory against the published asset digest and tagged inventory.
Compare the live catalogue's history with the previous tag. Review live
changes to the emergency switch, message or Service Pack number separately.
Keep the original input bytes and both SHA-256 values.
[Successor inputs](../packages/README.md#build-and-verify-the-updater-assets)

```bash
repo=kouts/best-classic-wb
previous_inventory="$review/BCWB-Inventory.json"
previous_catalogue="$review/previous-catalogue.json"
gh api "repos/$repo/releases/latest" --jq '{tag_name, assets: [.assets[] | {name, digest}]}' > "$review/stable.json"
tag=$(node -p 'require(process.argv[1]).tag_name' "$review/stable.json")
gh release download "$tag" --repo "$repo" --pattern BCWB-Inventory.json --dir "$review"
gh api -H 'Accept: application/vnd.github.raw+json' \
  "repos/$repo/contents/catalogue.json?ref=updates" > "$previous_catalogue"
file_sha256() { sha256sum < "$1" | cut -d ' ' -f 1; }
published=$(node -p 'require(process.argv[1]).assets.find(a => a.name === "BCWB-Inventory.json").digest' "$review/stable.json")
test "$published" = "sha256:$(file_sha256 "$previous_inventory")"
previous=$(node -p 'require(process.argv[1]).version' "$previous_inventory")
test "$tag" = "v$previous"
test "$(node -p 'require(process.argv[1]).latest' "$previous_catalogue")" = "$previous"
git merge-base --is-ancestor "v$previous" "$commit"
git show "v$previous:release/BCWB-Inventory.json" | cmp - "$previous_inventory"
git show "$tag:release/catalogue.json" > "$review/tagged.json"
node - "$review/tagged.json" "$previous_catalogue" <<'JS'
const [tagged, live] = process.argv.slice(2).map(file => require(file))
for (const key of ["schema", "baseline", "latest", "steps"])
  require("node:assert/strict").deepEqual(live[key], tagged[key])
console.log(live.enabled, live.message, live.packNumber)
JS
sha256sum "$previous_inventory" "$previous_catalogue" > "$work/previous.sha256"
sequence=(
  --previous-inventory "$previous_inventory"
  --previous-inventory-sha256 "$(file_sha256 "$previous_inventory")"
  --previous-catalogue "$previous_catalogue"
  --previous-catalogue-sha256 "$(file_sha256 "$previous_catalogue")"
)
```

## 2. Build the two installers and verify fresh installations

```bash
zip="$work/BestClassicWB.zip"
hdf="$work/BCWBInstall.hdf"
"$py" -B tools/distribution.py build --version "$version" --output "$zip"
"$py" -B tools/distribution.py build-hdf --version "$version" --output "$hdf"
sha256sum "$zip" "$hdf" "$work/BestClassicWB.sources.json"
```

Prepare an independent target reference on a closed HDF. Start from the last
approved installed reference and apply only the reviewed target changes to a
copy. Check the source ledger and installer effects against the tagged media,
including generated preferences, OS file moves, empty drawers, comments and
protection. Review the full filesystem delta, including the final version
marker. Keep the untouched clean AmigaOS 3.2.2.1 HDF for ownership tracing.
Keep the reference separate from both results.

On the shared WinUAE host, run one guest at a time. Hold both canonical
locks from before the idle check until the guest has exited. Relative to the
local Amiga projects directory, they are `gamelaunch/tmp/winuae/.smoke.lock`
and `launcher-benchmarks/local-runs/standalone/.guest.lock`. Leave any
existing session alone. If a runner stops early, verify the guest identity
and disk ownership under both locks before recovery.

Use separate disposable copies of the same clean OS image. Record the
Workbench profile and each test result. Mount the exact HDF read-only.
Extract the exact ZIP with Amiga UnZip to an empty long-name FFS volume.
Follow the normal installer for each medium. Close the emulator to flush
each result, remove any temporary
harness changes with a recorded inventory comparison, and cold-boot with
only the installed system disk attached. Confirm Workbench, the installed
version, BCWBUpdate and Help. Launch affected software through its usual entry
points on a clone if it writes preferences. Retain the exact tested media,
closed installed disks, and separate runtime notes for each installer.
[Installation and updater instructions](../README.md#installation)

Use the filenames below for the reviewed copies. Put the actual tested
media in `$review/tested/` and set `clean` to the path of the untouched
vanilla HDF. Record the boot and application results in `runtime-zip.md`
and `runtime-hdf.md` under `$review`.

```bash
: "${clean:?Set clean to the path of the untouched AmigaOS HDF}"
expected="$review/expected.hdf"
for media in zip hdf; do
  case "$media" in
    zip) source=$zip; name=BestClassicWB.zip ;;
    hdf) source=$hdf; name=BCWBInstall.hdf ;;
  esac
  "$py" -B tools/release_gate.py "--$media" "$source" \
    "--tested-$media" "$review/tested/$name" --reference "$expected" \
    --installed "$review/installed-from-$media.hdf" \
    --runtime-evidence "$review/runtime-$media.md" \
    --output "$work/$media-verification.json"
done
```

Both reports must be `matched` and use the exact same reference hash.
Investigate differences before continuing. Preserve the tested media and
reference bytes with the reports.

## 3. Build the update and exercise real upgrades

```bash
candidate="$work/candidate"
common=(
  --version "$version" --zip "$zip" --zip-report "$work/zip-verification.json"
  --hdf "$hdf" --hdf-report "$work/hdf-verification.json"
  --clean "$clean" --installed "$expected" --ledger "$work/BestClassicWB.sources.json"
  --candidate "$candidate" --diff "$work/diff.json"
)
"$py" -B tools/update_release.py build "${common[@]}" "${sequence[@]}" --notes "$work/notes.md"
archive="$candidate/Update-$previous-to-$version.lha"
"$py" -B tools/update_archives.py verify "$archive"
sha256sum "$archive"
```

Review `diff.json` outside the candidate. Confirm the adjacent versions, path
changes, metadata, updater replacement marker and any hooks. The LHA payload
must come from the target ZIP. Supply reviewed repeatable hooks with
`--pre-install` or `--post-install` on build when needed. Resolve an
undistributable delta or an unexpected generated change before proceeding.

Use the exact LHA on two new copies of the verified previous release.
Record the starting disk identities and verify the installed version.
Choose **Open local LHA** or pass the archive path to
`SYS:System/BCWBUpdate` from Shell. Both routes require confirmation.

- **Clean.** Check the preview and install the full step. If it replaces
  BCWBUpdate, relaunch it at the planned stop. Cold-boot with auxiliary
  volumes detached and launch affected software. Retain the closed upgraded
  disk for comparison with the target inventory.
- **Customized.** Prepare and review `custom-expected.json` before applying
  the update. Cover the union of managed keys and add relevant local content
  and drawer icons. Customize affected settings, files or icons and, where
  the delta retires a drawer, put an unrelated file inside. Leave backup on.
  On the disposable disk induce a controlled failure such as keeping an
  affected replacement in use. Record the error, saved state and installed
  version. Release the lock, retry or resume the same step, and confirm the
  original backup still contains the pre-update bytes and metadata. Check
  intended overwrites, retained local files and icons, and cold boot. Where
  hooks ship, verify they can run twice and record what they changed.
- Preserve the original LHA, failure and retry logs, backup proof and the two
  closed upgraded disks. Use the packages guide to write `clean.json` and
  `custom.json` with the exact archive, closed disk and expected inventory
  hashes. Record only checks actually performed.
  [Expectation and evidence format](../packages/README.md#build-and-verify-the-updater-assets)

For `custom-expected.json`, start with the target inventory. Mark removed
paths as `{"path":"...","type":"absent"}` unless they should survive.
For paths that must survive unchanged, use the hashes, sizes, comments
and protections from the customized **starting** disk. Never generate the
expectations from the result under test.

Each evidence file needs `schema` set to 1, nonempty `notes` and the
following fields. Record lowercase SHA-256 values for the exact files.

| Field | Clean upgrade | Customized upgrade |
| --- | --- | --- |
| `updateSha256` | Incoming LHA | Same LHA |
| `installedSha256` | Closed `clean-upgraded.hdf` | Closed `custom-upgraded.hdf` |
| `expectedSha256` | Candidate `BCWB-Inventory.json` | Reviewed `custom-expected.json` |
| `checks` | Boolean results for `coldBoot` and `affectedSoftware` | Boolean results for `coldBoot`, `preservation`, `backup`, `retry` and, for hooks, `hooksRepeat` |

Check the candidate catalogue with the updater's parser. The previous
version should see one adjacent step if updates are enabled. The target
should see no newer release. Check the planned stop after a self-update.
Keep the unpublished release off the public feed. An isolated HTTPS test
can also cover online discovery and transport.

```bash
"$py" -B tools/update_release.py verify "${common[@]}" "${sequence[@]}" \
  --clean-upgraded "$review/clean-upgraded.hdf" --clean-evidence "$review/clean.json" \
  --custom-upgraded "$review/custom-upgraded.hdf" --custom-expected "$review/custom-expected.json" \
  --custom-evidence "$review/custom.json"
```

The verify action writes `candidate/verified.json` only after all checks pass.
Keep that receipt together with the reviewed inputs and evidence locally.
Rebuild in new paths and reverify after changes to any tested input.

## 4. Stage for review

This step changes local files under `release/`. Use the approved release
checkout. Confirm HEAD still names the tested source commit before staging.

```bash
test "$(git rev-parse HEAD)" = "$commit"
test -z "$(git status --porcelain --untracked-files=all)"
node tools/release_asset.mjs stage "$commit" \
  "$zip" "$work/zip-verification.json" "$hdf" "$work/hdf-verification.json" "$candidate"
node tools/release_asset.mjs verify "$version"
git status --short -- release/
```

Review the two installers, inventory, staged catalogue, manifest and one
incoming LHA. Expect older staged LHAs to be removed. Keep review disks,
ledgers, logs, local expectations and raw verification reports private.
[Staging and release assets](../packages/README.md#stage-and-publish)

After the review, stage the release files in the local Git index.

```bash
git add -A -- release/
git diff --cached --name-status -- release/
git diff --cached --check
git diff --exit-code -- release/
```

Check the complete index before committing. Use a release-assets commit
that leaves the calculated version unchanged, such as
`chore: stage verified BCWB installers and update`. Rerun
`node tools/release_asset.mjs version` and
`node tools/release_asset.mjs verify "$version"` on the resulting commit.

## 5. Publish only after separate authorization

A push or merge to `main` can publish automatically. Get approval for the
exact verified version, source, staged assets and intended publication before
updating `main` or dispatching a workflow. Use the official main release job.
The prepare hook checks the semantic-release version and predecessor against
the staged manifest and live history. The job publishes the verified assets,
checks their GitHub digests and then advances the `updates` catalogue,
preserving its suspension flag, message and pack number.
[Release workflow](../.github/workflows/release.yml)

After publication, confirm that the tag contains the approved manifest and
the four downloadable assets match the reviewed bytes.

```bash
mkdir "$review/published"
git fetch origin main --tags
git show "v$version:release/manifest.json" | cmp - release/manifest.json
gh release download "v$version" --repo "$repo" --dir "$review/published"
for name in BestClassicWB.zip BCWBInstall.hdf BCWB-Inventory.json "$(basename "$archive")"; do
  cmp "release/$name" "$review/published/$name"
done
gh api -H 'Accept: application/vnd.github.raw+json' \
  "repos/$repo/contents/catalogue.json?ref=updates" > "$review/published/catalogue.json"
node - "$PWD/release/catalogue.json" "$review/published/catalogue.json" <<'JS'
const [planned, live] = process.argv.slice(2).map(file => require(file))
for (const key of ["schema", "baseline", "latest", "steps"])
  require("node:assert/strict").deepEqual(live[key], planned[key])
console.log(live.enabled, live.message, live.packNumber)
JS
npm view "best-classic-wb@$version" version gitHead dist.integrity
```

Confirm the npm version and commit match the release tag. The live
catalogue should have
exactly one new adjacent step with the correct size, SHA-256 and updater flag.
Confirm the emergency controls are intact. An authorized client smoke check
can confirm the previous release sees the offer and the target sees current.

If refresh alone fails after asset upload, review the workflow log and asset
digests, then request approval to dispatch against the same verified release
on main. If an asset is missing or different, stop and repair the publication
through an authorized release procedure before retrying. Keep the old
catalogue intact until the new release is complete. Resolve concurrent
history edits with the release owner. Treat Service Packs as a separately
reviewed operation using exact published LHAs.
[Catalogue and Service Pack procedure](../packages/README.md#stage-and-publish)

For installation failures, preserve the log, version, state, retained
packages and original backup. Follow the installed recovery guide before
clearing state or restoring files. Keep evidence of recovery on a disposable
copy. [Recovery guide](BCWBUpdate-Recovery.txt)
