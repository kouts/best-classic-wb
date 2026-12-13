# Candidate metadata guard verification

Local commit `989905b` adds a preparation and build guard for changes to existing Amiga protection masks and comments and replacements of existing Workbench icons or checked BCWB inputs. The guard compares each exact path and before and after values with the candidate declaration and records the reason. The reference was the closed 8,700-entry `5fd9b53` install. [Candidate tool usage](../../../../packages/README.md#prepare-a-candidate-update)

## Stale iGame and BenchTrash checks

- The stock-derived iGame 2.6.1 manifest failed preparation with an undeclared mask change from 0 to 2 on `Programs/iGame/iGame` and an undeclared replacement of the checked `iGame.MOS` input. The original pre-guard proposal failed build and produced no transport. [Blocked report](igame-blocked.json) [Build rejection](igame-blocked-build.log)
- The new development staging manifest retains mask 0 and declares the exact before and after hashes for the intentional MorphOS replacement. The A1200 overlay installed, cold-booted without the transport, and matched all 8,703 expected entries. A separate Blizzard 1230 IV copy opened iGame 2.6.1 via its real WBDock button. [Staging manifest](igame-candidate.json) [Proposal](igame-proposal.json) [Closed install](install-verification.json) [Dock click](dock-mask-0-after.png)
- BenchTrash 1.80 produced a byte-identical development proposal and built from the existing development proposal. The original stock BenchTrash proposal still verified all 8,689 entries using the `--stock` spelling. [Development proposal](benchtrash-proposal.json) [Stock verification](benchtrash-legacy-verification.json)
- All five automated tests passed. The CLI regression test creates a native hardfile fixture and detects both a blocked preparation and a rejected build, including when a stale proposal says it is ready.

## Fresh ZIP verification

The existing `5fd9b53` development ZIP installed on a checksum-verified disposable AmigaOS 3.2.2.1 hardfile with the A1200 profile. A fresh process cold-booted from the installed disk alone. All 8,700 entries and the volume label matched the development reference, including protection and comments. On a separate Blizzard 1230 IV copy, the real WBDock button opened the shipped iGame 2.4.6. [Installer completion](../../release-zip-guard-recheck/installer-complete.png) [Cold boot](../../release-zip-guard-recheck/rebooted-workbench.png) [Full inventory check](../../release-zip-guard-recheck/verification.json) [Dock click](../../release-zip-guard-recheck/dock-mask-0-after.png)

Both candidates remain staged. The reference disk and existing ViewFonts review session were preserved.
