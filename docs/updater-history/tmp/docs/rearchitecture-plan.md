# BestClassicWB rearchitecture plan

Reconstruct the published BestClassicWB 2.1.12 installation on clean AmigaOS 3.2.2.1. Keep the package versions, configuration, installer behavior, and Workbench experience pinned during reconstruction. Build and test locally on `rearchitecture/v2.1.12-baseline`. A push to `main` starts the existing GitHub and npm release workflow. Publication, installation profiles, and uninstall support are outside this phase. [Published 2.1.12 release](https://github.com/kouts/best-classic-wb/releases/tag/v2.1.12)

## Hardware target and WinUAE baseline

The project README specifies an A1200 with a 68030 and Fast RAM as the performance target. The Blizzard 1230 IV is a representative accelerator for that target. The published requirements describe an accelerated AGA Amiga or a similar WinUAE setup. [Project target](../../README.md#how-to-contribute)

Use the saved `A1200 OS 3.2.2.1 with 3.2 rom.uae` profile as the reference for routine WinUAE install and parity checks. It selects an A1200 AGA, Kickstart 47.111, a 68020 with a 68882, 2 MiB Chip RAM and 128 MiB Z3 RAM. The saved Blizzard ROM reference has no accelerator board selected. Run tests on disposable hardfiles with batch-local fixture media, and record any profile differences that affect the test.

Qualify accelerator-specific behavior and performance under a separate A1200/68030 setup with Fast RAM. The routine 68020 WinUAE parity and smoke evidence covers the specified emulated profile.

## Migration checkpoint after Batch 56

The final fresh WinUAE installation matched all 8,689 stock entries and the OS3.2 volume label. Across 121 entries, the catalogue owns 3,450 of 3,460 inventory files and all 373 drawers. The installer owns ten final files and eight literal removals. Together they cover 3,841 inventory effects with zero unexplained paths or ownership overlaps. The parity comparison excludes 20 timestamp-only drawer changes and reconciles 3,821 material path effects. [Coverage](../baseline/package-coverage.json) [Batch 56 parity](../baseline/startup-and-installer/rebuilt/installed-parity.json) [Distribution source ledger](../baseline/startup-and-installer/rebuilt/final/BestClassicWB.sources.json)

Batch 56 closed the final ownership group. Its checked BCWB sources supply the replacement startup scripts and three icons. The stock installer supplies the OS-derived files and copies the release help assets. [Migration queue](migration-queue.md) [Ownership evidence](../baseline/startup-and-installer/evidence.md)

The independent Batch 56 check confirmed the installed filesystem match and the on-disk enumeration order in all 662 drawers, including SYS:. Modification times differed in 3,454 files and 373 drawers, the same counts observed between two fresh installs of the published ZIP. The rebuilt and published ZIPs match at the member level, and repeated local rebuilds produce the same ZIP bytes. [Batch 56 verification](../baseline/startup-and-installer/rebuilt/verification.md) [Repeat stock comparison](../baseline/repeat-stock/comparison.json)

Batch 56 recorded two WBDock palette variants that differ by 405 pixels despite matching installed contents and metadata. The post-migration recheck reproduced both variants on independent stock installs with the same sampled library versions and live settings. The 68030 WinUAE spot check passed the floppy and archive fixtures. Reliable Workbench startup and hardware performance checks remain open. [Accelerator follow-up](../baseline/post-migration-compatibility/verification.md#a1200-and-blizzard-1230-iv-in-winuae) [Dock recheck](../baseline/post-migration-pm02-palette/verification.md#wbdock) [Post-migration issues](post-migration-issues.md)

Current runtime evidence covers the emulated A1200 configuration. The legacy controller ROM workaround for `pfs3aio-custom`, physical PC Card reset and hotplug timing, and removable SCSI swaps still need representative hardware or fixtures. Keep those as explicit test gaps. [PFS3AIO evidence](../baseline/disk-devices/rebuilt/verification.md#smoke-checks) [Storage and PC Card evidence](../baseline/storage-and-cards/rebuilt/verification.md) [Post-migration issues](post-migration-issues.md)

## Next work

Begin package maintenance from the pushed development checkpoint `5fd9b53`. Validate the existing candidate workflow on its verified WinUAE install, using a local staged candidate as a test fixture. Adopt a package update only when it fixes a reproduced bug and the maintainer explicitly approves it. [Next-phase handoff](migration-handoff.md#next-phase)

The [migration queue](migration-queue.md) and [pilot adoption review](#pilot-adoption-review) are complete. iGame 2.6.1 and BenchTrash 1.80 remain staged. The [post-migration issue log](post-migration-issues.md) retains the remaining reproductions and hardware coverage. Use the verified 2.1.12 control when checking whether a bug predates the rearchitecture.

## Completed ownership batches

After the named source-research items, five batches assigned the remaining installed changes to the catalogue or the stock installer. The final stock parity includes every path in these groups. [Coverage report](../baseline/package-coverage.json) [Migration queue](migration-queue.md)

| Batch | Files | Drawers | Scope |
|---|---:|---:|---|
| NewMeter and TinyMeter | 207 | 14 | Complete in Batch 52. The catalogue owns the expansion tree and drawer icon, active WBStartup pair, and dormant TinyMeter Enable files. [Source and ownership evidence](../baseline/newmeter/evidence.md) |
| Printing | 138 | 1 | Complete in Batch 53. The driver entry owns the 58 additional drivers and shared Devs/Printers drawer metadata. The BCWB overlay owns 80 icons, including replacements for 15 OS drivers. AmigaOS owns the original drivers, editor and tool binaries, and printer.device. The shared BCWB assets retain the CMD icon. [Source evidence](../baseline/printing/evidence.md) [WinUAE checks](../baseline/printing/rebuilt/verification.md) |
| Devices and datatypes | 97 | 11 | Complete in Batch 54. Owns five added monitor binaries, six DOSDriver mountlists, six datatype descriptors, 80 BCWB icon streams, and 11 shared drawer metadata entries. Batch 56 retains the two stock datatype moves. [Source evidence](../baseline/devices-and-datatypes/evidence.md) [WinUAE checks](../baseline/devices-and-datatypes/rebuilt/verification.md) |
| Workbench settings and shared assets | 184 | 25 | Complete in Batch 55. Four entries own shared settings, artwork, help and Processfile. Directory Opus, iGame, LhA, xadmaster and xfdmaster own their specific leftovers. [Source evidence](../baseline/workbench-settings/evidence.md) [WinUAE checks](../baseline/workbench-settings/rebuilt/verification.md) |
| Startup and installer operations | 15 | 1 | Complete in Batch 56. The catalogue owns five checked BCWB input files and the shared S drawer. The installer owns eight OS-derived files, two release help copies and the eight literal removals. Its relabel, replacement, relocation and protection effects are verified. [Source evidence](../baseline/startup-and-installer/evidence.md) [WinUAE checks](../baseline/startup-and-installer/rebuilt/verification.md) |

Each group records the package and shared BCWB inputs or installer actions against the installed inventory and the stock script. A fresh installation verified literal paths, bytes and Amiga metadata.

## Local reconstruction complete

The full local ZIP rebuilt all 3,459 shipped files with the stock installer. Repeat builds produced identical ZIP bytes. The rebuilt distribution installed on a fresh AmigaOS 3.2.2.1 disk and booted into Workbench. The comparison found no differences in paths, file contents, protection bits, or comments across all 8,689 installed entries. The source report traced 3,813 added or changed paths and recorded eight removals.

The batch 6 distribution sources ledger records all 3,459 shipped files, including 1,672 supplied by the catalogue. [Batch 6 parity report](../baseline/wbdock/rebuilt/installed-parity.json) [Source ledger](../baseline/wbdock/rebuilt/BestClassicWB.sources.json) [Windows build instructions](../../packages/README.md)

SnoopDos 3.11 and iGame 2.4.6 both launched on the rebuilt Workbench. The FBlit startup check reached the GUI launcher on both stock and rebuilt disks. Both reported that the stock FBlitGUI file lacked execute permission. The update report found iGame 2.6.1 and verified the downloaded candidate against its publisher digest. The installed build stays on 2.4.6. [Read-only update report](../baseline/rebuilt-2.1.12/update-report.json)

DeliTracker 2.34 and EaglePlayer 2.06 are catalogued in `a822ae8`. Both opened on the fresh rebuild. EaglePlayer reported the same `OS3.2:Temp/` startup warning on the stock installation. [Audio player batch checks](../baseline/audio-players/rebuilt/verification.md)

SongPlayer 1.62, INOVAMusic 3.1 and mpega.library 2.4 are catalogued in `432830e`. The fresh rebuild matched stock across all 8,689 entries. INOVAMusic retains the verified BCWB file while its upstream archive remains unresolved. The stock mpega library matches both the standalone 68020 integer build and EaglePlayer's bundle; no separate mpega command is installed. [Audio playback checks](../baseline/audio-playback/rebuilt/verification.md)

Batch 6 exercised actual WBDock selection of Directory Opus. Both stock and rebuild reproduced the launch failure with the stock protection mask. The same dock item opened the customized layout when execute permission was enabled on disposable copies. [Dock smoke results](../baseline/wbdock/rebuilt/verification.md#runtime-smoke-checks)

## Verified baseline and pilots

- A second stock install booted successfully and reproduced the original reference paths, contents, protection bits, and comments. Modification timestamps differed for 3,454 files and 373 directories, so report them separately and investigate them where a package needs them for correct behavior. [Repeat install comparison](../baseline/repeat-stock/comparison.json)

- The published ZIP matched all 3,459 files in the checkout of release tag `v2.1.12` at `8bd2da6`. The verified ZIP, stock installer, installed hardfile, input hashes, and inventories are saved locally in `tmp/baseline`.
- The stock installer completed in WinUAE 4.10.1 and Workbench booted. The install added 3,631 paths, removed 8, and changed 202. First boot produced no differences in the recorded path, content, and metadata fields. The earlier image scan matched 3,423 tracked files by content and found conflicting metadata observations for 927, which remain useful for provenance checks.
- The first catalogue and Windows build and verification commands are committed as `651d162`. Directory Opus 4.16 matched all 74 files and 15 directories, including its BCWB configuration and replacement icons, and launched on vanilla AmigaOS. The WBDock configuration and target match the reference. FBlit 3.79 matched all five files, including the executable protection on `C/FBlit`, and ran with its BCWB configuration in the guest. [Local package build instructions](../../packages/README.md)
- In the Amiga fixture, `COPY ALL CLONE` preserved file and drawer protection bits and comments on fresh and existing destinations. The tested LhA round trip preserved the file metadata and lost the drawer metadata. The catalogue currently builds transport hardfiles for testing. Release packaging is still an open decision.

## Reference capture and comparison

Record the release tag, commit, ZIP checksum, clean hardfile checksum, WinUAE version, and profile for each run. Keep the original hardfile and ROM local. Run the stock installer on a disposable copy and capture the before-install, after-install, and first-boot inventories. Record the volume label, file sizes and hashes, and protection bits and comments for files and drawers. Map additions, removals, moves, backups, and explicit protection changes to the installer steps wherever possible.

**Done when** repeated stock installs boot successfully and produce equivalent inventories under documented rules for timestamps and first-boot state.

## Package catalogue and migration

For each package, verify the exact shipped version and original archive, record the source URL and checksum, and map each input to its destination and Amiga metadata. Keep BCWB configuration, icons, patches, and shared assets identifiable. Document the provenance of release-derived files where the upstream archive remains unavailable. Make dependencies, shared destinations, and intentional overrides explicit. Include scripts, generated files, and other BCWB components in installed-path ownership.

Use the same Windows build and verification commands as the pilot. Compare each rebuilt package with the installed reference, then check its normal launch or integration in WinUAE.

**Done when** every installed path has a traceable origin and each migrated package has a repeatable build and verification procedure.

## Full distribution validation

Assemble the full 2.1.12 distribution from the documented inputs and install it on a clean AmigaOS 3.2.2.1 copy. Compare the complete installed filesystem and check the legacy installer's relabeling, backups, moves, removals, and protection changes. Verify Workbench boot and representative BCWB customizations, including Directory Opus settings and the replacement icons.

**Done when** there are no unexplained content, path, or metadata differences and the installer and Workbench checks pass. Save the comparison and test evidence locally.

## Package update workflow

The package update workflow is part of the rearchitecture. The 2.1.12 catalogue establishes which installed files belong to each package and which stock settings and Amiga metadata a candidate must preserve. The stock rebuild and its pinned versions remain the comparison baseline. [Brainstorming notes](BestClassicWB-brainstorming-notes.md#32-package-update-system-from-the-beginning)

The read-only tool checks pinned archive URLs and SHA-256 separately from release metadata. It discovers BenchTrash through Aminet, NewMeter through its publisher, and iGame through GitHub Releases. render.library records a manual 68020 variant check. The representative report captured BenchTrash 1.80, NewMeter 1.466, and iGame 2.6.1 as candidates. The distribution builder enforces byte parity with the published release. [Update tool](../../tools/update_report.py) [Usage](../../packages/README.md#check-upstream-inputs) [Representative report](../baseline/update-discovery/representative-report.json)

Ownership migration, read-only discovery, candidate preparation, WinUAE validation and pilot review are complete.

1. **Complete in `cbe85fd`.** Discover publisher-reported versions from representative Aminet and maintainer readmes, distinguish release versions from archive hash changes, and record manual review where automatic comparison is unsuitable. The rebuilt ZIP and source ledger matched Batch 56 byte for byte, and verification against the closed WinUAE image matched all 8,689 installed entries. [Baseline verification](../baseline/update-discovery/baseline-check/installed-parity.json)
2. **Complete in `ca598ed`.** Stage verified archives and candidate mappings separately. Repeated runs produced identical expected diffs for iGame 2.6.1 and the BenchTrash 1.80 ReAction build. iGame proposes 13 file changes, two new files and one new drawer. Its optional Urltext.mcc dependency is absent from stock. BenchTrash proposes two file changes. Both retain the installed icons, settings and existing Amiga metadata. The iGame update explicitly replaces the checked MorphOS executable alongside the 68k builds. [Preparation tool](../../tools/prepare_update.py) [iGame diff](../baseline/update-candidates/igame-2.6.1/update-diff.json) [BenchTrash diff](../baseline/update-candidates/benchtrash-1.80/update-diff.json) [Baseline parity](../baseline/update-candidates/baseline-parity.json)
3. **Complete in `a369d56`.** Build only the planned additions and replacements and verify the complete closed candidate disks after a cold boot. iGame 2.6.1 matched all 8,692 expected entries, including 13 replacements, two file additions and one drawer addition. BenchTrash 1.80 matched all 8,689 expected entries with two replacements. The iGame replay retained all 19 untouched file timestamps and BenchTrash retained its startup icon bytes, tooltypes and timestamp. Both pilots passed their tested Workbench routes on disposable copies. The iGame preview rendered in both copies, with a palette variation recorded in the paired report. [iGame pilot](../baseline/update-candidates/igame-2.6.1/pilot/overlay-replay/evidence/verification.md) [BenchTrash pilot](../baseline/update-candidates/benchtrash-1.80/pilot/verification.md) [2.1.12 baseline parity](../baseline/update-candidates/pilot-baseline-verification.json)
4. **Review complete.** The expected and actual diffs and smoke results are reconciled. Record an explicit decision for each candidate before adoption. [Pilot adoption review](#pilot-adoption-review)

**Done when** a maintainer can discover, prepare and test a package candidate with reproducible evidence while the 2.1.12 comparison remains available.

### Pilot adoption review

Both pilot disks matched their reviewed changes exactly. The baseline SHA-256 and the proposed diff hashes also matched the verification reports. All 8,689 entries from the original BCWB 2.1.12 install remain verified. The WinUAE pilot proves a local overlay onto 2.1.12. To package approved updates in a new distribution, use a separate development line and a build that accepts the approved layout and content changes. The stock distribution builder checks the published 2.1.12 archive and its exact contents. [2.1.12 baseline verification](../baseline/update-candidates/pilot-baseline-verification.json) [Stock distribution builder](../../tools/distribution.py)

- **BenchTrash 1.80 is the narrower candidate.** The two-file overlay updates the ReAction executable and guide. It retains the existing startup icon bytes, tooltypes and timestamp. Both builds confirmed and deleted a disposable file and its icon in the shipped `MODE=DELETE` configuration. The upstream release changes the stack used for recursion and handling of moves and links. Before including it in a development build, check cancellation and nested-drawer deletion against stock on disposable copies. The pilot covers the saved 68020/68882 profile. [BenchTrash evidence](../baseline/update-candidates/benchtrash-1.80/pilot/verification.md) [Aminet readme](https://ftp.fau.de/aminet/util/wb/BenchTrash.readme)
- **Keep iGame 2.6.1 staged for a library test.** The 13 replacements and three additions matched the proposal. The 68k launcher opened with the shipped empty list, existing MUI settings and optional Urltext.mcc absent. The preview rendered and its pixels matched the archived stock run. The same-day stock capture used a different palette. The upstream changes include list load/save and scan improvements, so use a populated disposable WHDLoad library to check a repeated scan, save and reopen, and one launch before adopting it. The packaged MorphOS executable was checked by hash. [iGame replay](../baseline/update-candidates/igame-2.6.1/pilot/overlay-replay/evidence/verification.md) [Paired iGame smoke](../baseline/update-candidates/igame-2.6.1/pilot/retry/evidence/verification.md) [iGame release notes](https://github.com/MrZammler/iGame/releases/tag/v2.6.1)

Both versions remain local candidates pending the package decisions. The pilot closes the update-workflow validation using one GitHub and one Aminet package.

## Decisions to resolve

- Which timestamp fields matter for reproducibility and how to compare them.
- Which release archive format preserves the required metadata, and which WinUAE checks can run unattended.
- How to express shared ownership, dependency ordering, and install-time operations in the JSON catalogue.
- Where to store redistributable archives and how to obtain restricted or hard-to-find inputs locally.
- Which upstream sources can provide reliable, scriptable update metadata.
