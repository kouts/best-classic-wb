# BestClassicWB updater handoff

Resume updater work on `maintenance/update-discovery`. Its starting point is
BestClassicWB `v2.2.0` (`2416a57`), published on GitHub and npm. The branch
contains the updater and discovery changes, with the shipped package pins still
at the 2.2.0 versions. The [package runbook](README.md#update-a-local-package)
has the command and option reference. The [discovery audit](update-discovery.md)
records the source and disposition of each reviewed catalogue entry.

## Move to another computer

Carry the Git branch and copy the local test inputs separately. To transfer
the local branch without publishing it, create a Git bundle from the source
checkout and place a copy beside the destination checkout.

```sh
git bundle create ../bcwb-updater.bundle maintenance/update-discovery
```

In a BestClassicWB clone on the destination computer, import it from a
different checked-out branch, then switch to the updater branch.

```sh
git bundle verify ../bcwb-updater.bundle
git fetch ../bcwb-updater.bundle refs/heads/maintenance/update-discovery:refs/heads/maintenance/update-discovery
git switch maintenance/update-discovery
```

Paths below are relative to the repository root. Preserve the reference disks
and copy them for each test. The SHA-256 values identify the original files.

| Local file or directory | Purpose |
| --- | --- |
| `tmp/baseline/post-parity-icon-followup/test.hdf` | Closed, verified 2.2.0 development reference used by `prepare` and `verify`. SHA-256 `e8226221cae2b1f6020c2af9663d4152f2a4b048d787c12153c0ef5206c9b587`. |
| `tmp/baseline/BestClassicWB-v2.1.12.zip` | Stock build input for the development ZIP used by `apply` and the release build. SHA-256 `e6bc79df8caf0c1fe559d34bc05a626f29b833e9aaa7e710e65514b56352e5d9`. |
| `tmp/baseline/distribution-archives/` | Exact pinned archive cache. Copy it for reproducible builds, especially for historical downloads. |
| `tmp/baseline/update-candidates/benchtrash-1.80/` and `tmp/baseline/update-candidates/igame-2.6.1/` | Candidate JSON, archives, and initial comparisons. Use the guarded development iGame manifest under `tmp/baseline/package-maintenance/candidate-change-guards/igame-candidate.json`. |
| `tmp/baseline/package-maintenance/updater-cli-pilot/` and `tmp/baseline/post-2.2.0-xad-arj/` | BenchTrash updater rehearsal and ARJ reproduction evidence, including the XAD beta comparison. |
| `tmp/docs/` | Original brainstorming, plans, queue, issue log, and migration handoff. Keep these notes at their original paths to preserve their relative links. |
| `tmp/baseline/release-gate-pilot/workflow-inputs/reviews/` | Existing release reviews. The 2.2.0 review directory is named for the published ZIP SHA-256, `e4ec5c59882287fbea8f6484922a75e068f1bd7c1f40625d8bfd30dcae8e6143`. |
| `tmp/playground/` and `tmp/playground-fixed/` | Preserved stock and fixed playground material. Use disposable copies for experiments. |

Bring the saved WinUAE AmigaOS 3.2.2.1 A1200/68020 and Blizzard 1230 IV profiles,
your AmigaOS media and ROMs, and a clean AmigaOS hardfile for fresh installs.
Review host and mount paths after moving the profiles. The Blizzard profile used
the optional AmigaOS CPU/MMU libraries. Recreate the Python environment on the
destination. For inputs stored elsewhere, set `reference`, `stockZip`,
`archiveCache`, or `runs` in `tmp/updater/config.json` as shown in the runbook.
Rerun preparation and verification on the destination because previous runs
record the checkout commit, absolute paths and evidence hashes.

## Original project notes

The [updater history](../docs/updater-history/README.md) contains the original
project notes and evidence from the transfer archive. Its `tmp/docs/` directory
holds the six original Markdown files, including the brainstorming discussion,
rearchitecture plan, migration queue, remediation plan, issue log, and earlier
handoff. The
[discovery audit](update-discovery.md) in Git covers the per-package source
research. The local verification reports and runtime notes under
`tmp/baseline/` preserve the evidence behind the plans and issue log.

A notes transfer archive uses repository-relative paths. Restore its `tmp/`
tree at the root of the destination checkout so the relative links still point
to their intended files. Some links rely on disks, archives, logs, or images
from the local evidence directories listed above. Use this handoff and the
package runbook for the current workflow. The original notes also document
older workflows and checkpoints.

## First run on the destination

Use Python 3.12 or newer. From PowerShell in the repository root, run

```powershell
python -m venv tmp/package-venv
& ./tmp/package-venv/Scripts/python.exe -m pip install -r tools/package-requirements.txt
& ./tmp/package-venv/Scripts/python.exe -m unittest discover -s tools
.\bcwb-update.cmd check benchtrash igame
```

In Windows Git Bash, the last command is
`./tmp/package-venv/Scripts/python.exe tools/bcwb.py check benchtrash igame`.
For discovery on Linux or WSL, use the same Python entry point with a local
venv at `tmp/package-venv/bin/python`. Full staging, WinUAE verification, and
ZIP rebuilding were exercised on Windows. The build currently uses Windows
`tar.exe` with LhA support, 7-Zip, and the Amiga LZX CLI (`lzx.exe`, tested with
v0.1.5) on `PATH`. Release asset staging also uses Node.js.

## How the updater works

1. `check` reads the `updates` rules in `packages/*.json`. A rule points to a
   GitHub release and asset pattern, a publisher readme with a numeric `Version:`
   header, a publisher page with a matching versioned archive link, or a manual
   review source. Use `check --json` for a complete report and the separate
   `tools/update_report.py report` command to audit pinned archive integrity.
2. `prepare <package>` stages the archive, candidate manifest, exact diff,
   review and WinUAE transport. Automatic preparation handles simple mappings.
   For multi-archive layouts, changed paths or bundled components, use a reviewed
   manifest and explicit archive cache. For a known fixture, use the [BenchTrash
   example](README.md#update-a-local-package). A source hit alone establishes
   neither runtime compatibility nor an upgrade decision.
3. Review the diff, affected callers, CPU/FPU variant, ownership, runtime
   dependencies, Amiga protection and comments, icons and settings. An optional
   agent can review `review.md`, `proposal.json` and the manifest diff. The
   Python tools perform routine checks and run without an agent.
4. Test on a disposable copy of the exact reference with `candidate.hdf` mounted
   read-only. Run `Execute BCWB-Package:Install`, detach the transport, cold-boot,
   exercise the affected entry point, record `runtime.md` and close WinUAE.
   `verify <package>` compares the full closed disk against the proposal.
5. Adopt a package upgrade only for a reproduced bug and with explicit
   maintainer approval. `apply <package> --issue <reference>` rechecks evidence,
   builds and validates the development ZIP in isolation, then leaves the
   changes unstaged on a local `update/<package>-<version>` branch. Use the
   [candidate tools](README.md#prepare-a-candidate-update) for reviewed path
   and metadata changes beyond what CLI `apply` supports.

An approved package change still needs a fresh install and cold boot before
release. Follow the [release gate](README.md#prepare-a-verified-release).
`packages/*.json` files are release build inputs, so even a discovery-only
edit changes the release fingerprint and requires restaging before publishing.
GitHub Actions publishes the staged, verified ZIP after merges to `main`.

## Verified progress and open work

- `7580f4e` introduced the CLI. The BenchTrash 1.80 rehearsal on
  `rehearsal/benchtrash-1.80-updater` passed candidate overlay verification
  and fresh ZIP install verification at 8,700 entries each. On the Blizzard
  1230 IV, the AppIcon confirmation and delete path, settings and guide worked.
  The rehearsal was a test of the updater and BenchTrash 1.80 remains a candidate.
- `06a18a4`, `d5e25de` and `4bcd6b2` expanded discovery and documented ViewFonts
  and the Aminet follow-up. At `4bcd6b2`, all 24 host tests passed. The full
  check found 8 newer releases, 20 same-version results, 48 manual reviews
  and 47 unconfigured entries across 123 packages. Those are discovery results
  from 25 November 2026. Re-run the check for current versions.
- The discovery-only rebuild matched the 2.2.0 ZIP and source ledger byte for
  byte. A separate clean install of the published 2.2.0 ZIP cold-booted and
  matched all 8,700 entries, including contents, protection bits and comments.
- iGame 2.6.1 remains a candidate for the iGame package shipped by BestClassicWB.
  The original proposal would have restored protection mask `2` and blocked
  WBDock launch. The guarded development proposal preserves mask `0`. A cold
  boot matched 8,703 entries, and the guarded build launched via WBDock on the
  Blizzard profile.
- XAD 12.1 and upstream 68k 13.0 TestBuild 3 restored incorrect dates for
  Unix-host ARJ members. This upstream issue is deferred. BCWB's shipped
  `C:UnARJ` restored the expected dates in the same test.

The next updater review can start with the targeted `check` above, the unit
tests and, when runtime verification is needed, a disposable BenchTrash
fixture using the transferred reference. Keep package adoption tied to the
reproduced issue and the exact candidate evidence.
