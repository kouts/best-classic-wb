# iGame 2.6.1 WinUAE pilot

**Status: blocked before guest installation.** The staged candidate and read-only transport were built and verified, but no installed candidate diff or runtime smoke result was produced.

## Inputs and artifacts

- Repository: F:\BACKUP\My Files\Software Projects\best-classic-wb on rearchitecture/v2.1.12-baseline.
- Staged proposal: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\update-diff.json; 13 changed files, 2 added files, 1 added drawer, no removals, 8,692 expected final entries.
- Candidate manifest/archive: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\candidate.json; F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\archives\iGame-v2.6.1-20260503.lha (SHA-256 964462bf7c431c86122288634c16464f1ea34cbdfa9d9439328db4f27ba83421).
- Candidate transport: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\transport\igame-2.6.1.hdf (SHA-256 A2D03C491BB7111A27BD4EB7F418049295DD15374B8FC40C22BDFD7846C09A64). Built by tools/candidate_update.py and verified against the candidate manifest: 34 files and 10 package directories.
- Install target: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\install\igame-2.6.1-installed.hdf (SHA-256 A93795E88972599EF663F61E89B649DDD8605DD95A53EA3710331ABB7E5E2957), a disposable copy of the reference stock HDF.
- Reference stock HDF: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\BCWB-v2.1.12-installed.hdf (SHA-256 A93795E88972599EF663F61E89B649DDD8605DD95A53EA3710331ABB7E5E2957; unchanged).
- Install profile: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\install\install.uae. It specifies A1200 AGA, Kickstart 47.111, 68020 + 68882, 2 MiB Chip RAM, 128 MiB Z3 RAM, DH0 writable, and candidate transport IGAME read-only. The profile configuration was checked before launch.

## Pilot result

WinUAE 4.10.1 loaded the candidate profile. Diagnostic mount-configuration and screenshot requests through the shared WinUAE IPC pipe returned no usable data, and Windows capture timed out twice on an “Amiga” window whose owning process could not be established. I stopped only the candidate process I had started; I did not issue an installer command or continue with guest runtime actions.

- Installer launch: **not reached**. Execute IGAME:Install was not issued.
- Candidate cold boot after install: **not run**.
- Actual installed diff: **not produced**. tools/candidate_update.py verify was not run against the unchanged stock copy as a substitute for an installed result.
- Paired stock 2.4.6 / candidate 2.6.1 smoke: **not run**. No smoke copies were made.
- Normal Workbench launch, shipped game list/configuration, missing optional Urltext.mcc, and Batch 45 GuiGfx preview: **untested**.
- 68020 68k runtime paths and MorphOS path: **untested**; the proposal includes a MorphOS executable update, but the profile cannot exercise it.

## Evidence and limitations

- Build log: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\build.log.
- Candidate transport verification: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\transport-verify.log.
- Generic legacy package verifier attempt: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\legacy-package-verify.log. It reports expected candidate payload differences against the old stock package manifest, so it is not evidence of a build defect.
- Install start and IPC observations: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\install-start.log, F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\install-live-mounts.txt, F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\mounts-recheck.txt, and F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\install\winuae\winuaebootlog.txt.
- Checked mount configuration: F:\BACKUP\My Files\Software Projects\best-classic-wb\tmp\baseline\update-candidates\igame-2.6.1\pilot\evidence\install-mounts-config.txt.
- No unexpected installed diff exists to diagnose. The stage-2 proposal and production pins were not changed. All candidate transport, target copy, profiles, and logs remain under this candidate's ignored pilot folder.



