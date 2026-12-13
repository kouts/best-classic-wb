# BestClassicWB post-migration remediation plan

Use this plan to work through the findings from the published versus rebuilt 2.1.12 comparison. The [issue log](post-migration-issues.md) holds the original evidence. The index below assigns each recorded observation to a workstream. Several observations share one cause or test, so work them together where the evidence supports it.

Use the verified Batch 56 install and the published ZIP as controls. Make approved fixes on a local development line and run tests on disposable hardfiles. Keep all work local. See the [rearchitecture plan](rearchitecture-plan.md) for the full assembly milestone and the [WinUAE runbook](migration-handoff.md#winuae-reference-profile) for the routine A1200 profile.

## Order of work

1. **Prepare the paired WinUAE run and investigate unexplained differences** (PM-01 and PM-02). Repeat the ZOO-to-ARJ sequence early because the alert interrupts extraction. Record the palette findings independently.
2. **Triage output integrity and shipped launchers** (PM-03 and PM-04). Start with UnADF on raw FFS and gzip. Then test Directory Opus from WBDock and the `DOpusRT` actions together. These cover the first two small fix batches.
3. **Repair shipped configuration and review dependencies and upgrades** (PM-05 and PM-06). Group fixes by owner and caller. Stage any proposed dependency or package version change for explicit adoption review.
4. **Fill remaining compatibility and hardware gaps** (PM-07 and PM-08). Start these checks when the fixtures are available. Close already-verified checks with their evidence and keep specific follow-ups for routes outside that coverage.

Diagnostics and isolated candidate tests can start with the existing tools. For the first integrated build, complete the local assembly milestone with pinned 2.1.12 inputs and verify fresh-install parity. Then build and install the approved fixes through that same path and verify their combined expected diff.

The first integrated development install passed on `rearchitecture/post-migration` in commit `c28f2bc`. The normal installer and current package inputs include the four binary fixes and 18 execute permissions. Use the expected development changes to verify subsequent installs. [Integrated verification](../baseline/post-migration-integrated/verification.md)

## PM-01 WinUAE and installer harness

Use fresh WinUAE processes, isolated capture drawers, disposable hardfiles, and matched profiles and fixtures. Wait for the correct vanilla or BCWB Workbench readiness signal and each probe's result file. Reuse the corrections for LF scripts, log drawers, menu selection, screenshot limits, PC Card insertion and ARexx targets. Test cold boot and warm reset separately for the blank NoFPU screen, PFS restart and ZIP-install crash. Record the UnZip `TZ` warning and compare timestamps separately.

**Done when** the paired install and smoke run can be repeated from the recorded inputs, corrected setup issues have linked evidence, and remaining emulator failures have a reproducible case or open test record.

## PM-02 Unexplained comparison differences

- **Voodoo-X ZOO then ARJ recheck complete.** Two sequence runs per build and one ARJ-only run per build passed. Keep the original alert open as intermittent. If it returns, capture the session history, memory and runtime dependency state around the alert. Compare loaded MUI and xadmaster libraries and trace failed lookups on a separate matched run. [WinUAE recheck](../baseline/post-migration-pm02/verification.md)
- **WBDock recheck complete.** Independent stock installs reproduced both historical dock palette variants. The active libraries and live FullPalette settings matched. [WinUAE recheck](../baseline/post-migration-pm02-palette/verification.md#wbdock)
- **MultiView recheck complete.** Independent stock installs reproduced both historical shared-screen variants for all six fixtures. Five separate-screen controls matched across all three installs, and all selected classes and sampled library versions and counts matched. [WinUAE recheck](../baseline/post-migration-pm02-palette/verification.md#multiview)

**Done when** each difference has a documented cause, a verified fix, or an explicit open decision backed by the repeated controls. A rebuild-only repeat should be investigated as a possible regression.

## PM-03 Data integrity and command results

**First six findings reviewed.** Four local candidates passed runtime and combined cold-install verification. The first set left direct UnADF gzip handling for the installed follow-up. The CopyIcon legacy fixture finding is deferred pending a real-world reproduction. The next checks isolated the ARJ Unix-host date conversion, fixed the redirected Zip version probe and verified the HackProPack result convention. UnADF gzip and load status are fixed and verified in `7bcdb63`. `8ddf7f4` fixes Unix archive and member dates in C:UnARJ and preserves Unix dates on extraction. The Voodoo-X/XAD ARJ reader remains open. [Installed follow-up](../baseline/post-migration-format-followup/verification.md) [Follow-up evidence](../baseline/pm03-pm04-followup/verification.md) [Candidate evidence and review comments](../baseline/pm03-data-integrity/verification.md)

- **UnADF** is the first fix investigation. Reproduce the 82-byte FFS padding case, then use an exact block, a file with a partial final block, and equivalent raw and gzip images. Compare extraction lengths and hashes to known payloads. Trace gzip through the configured archive path and check failure reporting on unreadable input. Retest the shipped invocation as well as the diagnostic call.
- Check **rawread** with and without `.adf` in the supplied name and exercise the real caller. Check **CopyIcon** with ordinary tooltypes and the legacy `ToolWindow` field. Compare destination images, tooltypes and other metadata before and after the write.
- Check **DMS, UnTAR and ARJ** dates separately from extraction bytes. Reproduce the exploratory **Zip** stall with the exact command and matched controls. Confirm the **HackProPack** match and miss output and status with the recorded inert fixture.

**Done when** verified payloads have the exact expected bytes and lengths, success and failure are distinguishable at the tested entry point, and naming, metadata and date findings have a recorded fix or compatibility decision.

## PM-04 Shipped launch paths and execute protection

**Directory Opus candidate verified.** Two execute-bit changes passed the full cold-install inventory check. WBDock opened the customized application and AntiVirus started VirusZ. Icon Info and Archive bank ZIP creation passed with their downstream commands enabled on disposable copies. ADF and Raw Read both recovered the full floppy. Arc Ext recovered ZIP, TAR, ARC, ARJ and ZOO payloads after enabling their downstream commands, and GZIP passed with ixemul in RAM. The follow-up six-file overlay cold-booted and matched all 8,689 expected entries. [Overlay inventory](../baseline/pm04-dopus-routes/candidate/install-verification.json) [Launcher evidence](../baseline/pm03-pm04-followup/verification.md#directory-opus-from-wbdock) [Imaging and archive evidence](../baseline/pm04-dopus-routes/verification.md)

**LhA, LZX, DMS and Voodoo-X follow-up verified.** Arc Ext recovered the exact LhA and LZX members and wrote the exact DMS image to disposable DF1. Voodoo-X opened from WBDock after a single protection change. The four-file overlay cold-booted and matched all 8,689 expected entries. [Combined inventory](../baseline/pm04-dopus-routes/followup/candidate/install-verification.json) [Archive and dock evidence](../baseline/pm04-dopus-routes/followup/verification.md)

**Six startup and launcher checks complete.** FBlitGUI opened through Workbench Execute. TitleShadow registered TSPORT on startup and retained FText under its wrapper. JanoPrefs and ABackup Preferences opened from inside their applications. WHDLoad launched and returned through both Shell and WBLoad. Processfile displayed TXT and dispatched HTML through a RAM-only browser profile. `5ea72b7` now returns the OpenURL status and fixes local filenames. Enabled and disabled profiles were verified. Browser rendering still requires an installed browser. [Installed follow-up](../baseline/post-migration-format-followup/verification.md) The six-permission candidate passed the full inventory check and kept the changed files' native dates. [Launcher evidence](../baseline/pm04-dopus-routes/launchers/verification.md)

**ViNCEd, launch helpers and commodities verified.** SetVNC and OpenURL Preferences opened from their shipped icons. OpenDrawer worked from Shell and Directory Opus, WBRun completed SYNC, ToolAlias worked from both entry points, and ClickNot set DF0 no-click and returned 0 from Shell. Commit `c0832aa` passed a fresh install and cold-boot comparison. [Integrated verification](../baseline/post-migration-launcher-install/verification.md)

Commit `c25cb9d` integrated and verified fixiff, FileX, SimpleFind, ABackup and SetTDDelay. The fresh WinUAE install matched all 8,689 expected entries. [Utility verification](../baseline/post-migration-utility-install/verification.md) Commit `6febbfc` integrated and verified TSgui, TransADF and UnADF across their tested Shell, Workbench and Directory Opus launch paths. The fresh WinUAE install matched all 8,689 expected entries. [ADF launch verification](../baseline/post-migration-adf-install/verification.md) Commit `1660271` enabled Zip, UnTAR, ProcessIcon and CopyIcon. WinUAE verified the installed Shell commands, CopyIcon from Workbench, and Directory Opus ZIP and Icon Info. The fresh install matched all 8,689 expected entries. [Archive and icon verification](../baseline/post-migration-archicon-install/verification.md) Commit `6d26ab6` enabled CharMap, NewMode and PowerSnap. WinUAE verified the Shell and Workbench launches, NewMode's saved settings after a cold boot, and PowerSnap's settings shortcut and Exchange route. The fresh install matched all 8,689 expected entries. [CharMap and commodity verification](../baseline/post-migration-charmap-commodities-install/verification.md) Commit `cb3cd3b` enabled SCSIMounter, CardPatch and CardReset. WinUAE verified the read-only RDB mount and control, the SCSIMounter Workbench launcher, CardPatch task activation and CardReset's timed Gayle pulse. The fresh install matched all 8,689 expected entries. [Storage and card verification](../baseline/post-migration-storage-install/verification.md) Four local launcher batches passed WinUAE checks and the fresh 8,689-entry install comparison. They cover JanoEditor and SimpleFind Preferences in `dd52eed`, exe2arc and HackProPack in `0b5335b`, Gui and Gui4Cli in `6edae8a`, AmigaKeyRemapper in `95b8b77`. [Four-batch verification](../baseline/post-migration-four-launchers/verification.md) Four more local WinUAE batches passed the fresh 8,689-entry inventory check. They cover XAD in `38c937b`, XFD in `bc476ec`, PM CPU Usage Monitor in `4009ccb`, VirusZ in `bc97a33`. [Framework, monitor and scanner verification](../baseline/post-migration-frameworks-monitor-virusz/verification.md) Four further local commands passed their WinUAE checks and the fresh 8,689-entry inventory comparison. They cover MiamiDx in `877dbca`, Amiga Explorer in `9b335b6`, DoMIME in `f89d967`, PPLoadSeg020 in `b72d127`. [Offline launch and loader verification](../baseline/post-migration-offline-tools/verification.md) Continue in small groups through the other startup and commodity, Shell and script helper, preferences and editor, storage and network, archive and icon findings. Map affected files to their callers and use targeted permission, launcher or error-reporting changes.

**Done when** intended routes work through the shipped caller, affected working routes still pass, and the installed inventory reports precisely the approved protection, script or config changes.

## PM-05 Shipped configuration, icons, shortcuts and help

SimpleFind opened with a canonical drawer name and positional icon name. MagicMenuPrefs opened from direct double-click and from ARexx icon selection followed by MENU INVOKE ICONS.OPEN. Its direct ARexx ICON OPEN form still returned 0 with only the drawer visible. NewMode's first-run warning has a documented disposition in the issue log. [Workbench checks](../baseline/post-migration-format-followup/verification.md#workbench-launches-and-tools-menu) Exercise settings after a cold boot where persistence matters.

Tools > Unarchiver opened the selected ARC and reported unknown format for plain text. Both are expected. [Menu checks](../baseline/post-migration-format-followup/verification.md#workbench-launches-and-tools-menu)

Four PM-05 batches passed the WinUAE launch checks and the fresh 8,689-entry install comparison. They cover the XAD guide icon in `8756f10`, EjectADF's menu and shortcut in `104aa6b`, FMSsys and Directory Opus's FF0 action in `9325fbd`, and TinyMeter's Leather path in `0e18fe3`. [Workbench paths and settings verification](../baseline/post-migration-workbench-paths/verification.md)

Four more PM-05 batches passed their WinUAE checks and the fresh 8,692-entry inventory comparison. They cover EaglePlayer startup in `a8383fd`, the ToolAlias shortcut in `166cd51`, TransADF's linked readme in `43a3b40`, and SimpleFind's preferences and help in `42da550`. [Application startup and help verification](../baseline/post-migration-app-settings/verification.md)

Four further PM-05 batches passed their WinUAE checks and the fresh 8,697-entry inventory comparison. They cover ARC, ARJ and ZOO projects in `b2cf1d7`, DMS projects in `51d24e9`, the Gui4Cli assign in `e58c572`, and the DoMIME profile in `8f76bd3`. [Project routes and runtime defaults verification](../baseline/post-migration-project-routes/verification.md)

**Done when** each intended route reaches the correct asset or application and behavior confirmed to be expected has a documented disposition.

## PM-06 Dependencies and version candidates

The approved 68020 ixemul.library 48.0, execute permissions for C:gzip and C:unrar and 180,000-byte Directory Opus RAR stacks passed the fresh 8,698-entry WinUAE install in a8ff2de. Both Shell and Arc Ext recovered the expected payloads. [Installed checks](../baseline/post-migration-dependencies/verification.md#ixemul-and-rar)

The optional datatype review is recorded in 3f97d2b. The four classes are in complete author packages. FAXX and SuperView SVG rendered alongside BMP. LJPG rendered when isolated from JFIF. akNAIL opened and thumbnail decoding awaits a fixture. [Datatype checks](../baseline/post-migration-dependencies/verification.md#optional-datatype-classes)

The NewMeter review is recorded in 8ffe57c. The original 1.431 showed 100% at idle. Disabling IDLETASK reduced the idle reading to 60%. With the shipped icon, the 1.466 candidate read 0%, 100%, 0% across idle, timed load and recovery. The pinned 1.466 archive was adopted for both installed copies in 78d0ce3. WBStartup and Expansion launches passed on the fresh 8,698-entry install. [Candidate checks](../baseline/post-migration-dependencies/verification.md#newmeter) [Installed checks](../baseline/post-migration-newmeter/verification.md) The Expansion icon enables IDLETASK in 6d72ba8. Its isolated WinUAE run measured 0%, 100%, 0% across idle, timed load and recovery. [Expansion check](../baseline/post-migration-newmeter-idletask/verification.md)

**Done when** each missing dependency or version candidate has an explicit local decision and any approved change passes its consumer routes on a fresh install.

## PM-07 Optional routes and compatibility coverage

TSgui's installed Shell GZIP route passed in WinUAE. Reading DF0 produced a valid ADZ, and GZIP VERIFY restored it to disposable DF1. The native and independent decodes, raw readback and closed DF1 all matched the 901,120-byte original. [Round-trip verification](../baseline/post-migration-tsgui-gzip/verification.md)

Workbench Font Preferences Save persisted through a cold boot. A single CopyIcon group drop transferred both planar images to an ordinary tool and project with their tooltypes and other metadata preserved. [Font and icon checks](../baseline/post-migration-compatibility/verification.md#workbench-preferences) The Unix ARJ date defect is in the shared XAD reader. Both local candidates failed to load and an m68k beta source inspection found the same DOS conversion. [Open XAD investigation](../baseline/post-migration-compatibility/verification.md#voodoo-x-and-xad-arj-timestamps)

Record the precise paths that already passed. Prioritize optional routes invoked by shipped settings. Use deterministic fixtures for TSgui GZIP, other archive and depacker paths, PPLoadSeg activation, XPK methods and callers, EaglePlayer and XFD consumers, and the Workbench screen or GUI library callers. Review PM options, Copper-Demon settings, CopyIcon multiselection and icon families, preference writes, and the remaining verified-library test limits per the index. Use benign fixtures for VirusZ coverage and record the limits of those fixtures.

**Done when** each coverage gap has a recorded pass, a fixture or platform dependency, or a scoped deferral. Record observed version-field differences such as PowerPacker's file and loaded-library values with the corrected diagnostic.

## PM-08 Hardware, performance and external peers

Use a separate A1200/68030 and Fast RAM setup representative of the Blizzard 1230 IV. Record CPU, memory, ROM, storage and peripherals and compare boot, responsiveness and targeted routes on stock and development installs.

The WinUAE A1200/68030 and Blizzard 1230 IV comparison confirmed 64 MiB of Fast RAM, the read-only DF0 fixture and ARC bytes. The CPU-library warning and intermittent blank Workbench have stock evidence. A stock repeat opened the drawer and a development control opened it with FBlit omitted. Work on reliable desktop startup and representative hardware timings remains open. [Comparison and scope](../baseline/post-migration-compatibility/verification.md#a1200-and-blizzard-1230-iv-in-winuae)

The matched MMULibs follow-up cleared the warning and drew the desktop on all six library-enabled cold boots with FBlit active. After Return, both library-free stock controls opened the drawer and both development controls stalled. The AmigaOS CPU support files stay optional. The cause of the library-free stall and representative hardware timings remain open. [CPU-library test results](../baseline/post-migration-cpu-control/verification.md)

- **Storage and cards** include physical PC Card reset, hotplug and timing, cnet and a compatible 3c589 card, SCSIMounter with removable SCSI and RDB mount flags, the legacy controller ROM and `pfs3aio-custom`, CD and ACDPlay, and the optional CF0/JAZ/ZIP mount routes.
- **Peers and alternate platforms** include MiamiDx end-to-end traffic, Amiga Explorer serial and TCP/IP transfer with a disposable peer, and asyncio's WarpOS entry points with a compatible runtime.
- **Output devices** include printing beyond the CMD fixture, graphics and PostScript, optional monitor modes, physical timing and RTG where the associated test calls for it.

**Done when** each route has representative evidence or a named missing fixture and a concrete resumption step. Hardware-qualified results and emulator results should identify their profiles.

## Verification and closeout

For each batch, record the issue-log entries, original evidence status, exact repro and expected installed delta. Run stock and development checks under matched conditions. Re-run the affected Shell, Workbench, menu, startup or installer routes using the fixtures from the issue log. After cold boot, compare the closed hardfile against the approved inventory, including literal path and case, entry type, bytes, Amiga protection, comments and volume label. Check timestamps separately for cases that depend on them.

Record a disposition with linked evidence for every indexed observation. Use **Fixed and verified**, **Expected behavior**, **Harness corrected**, **Verified within stated scope**, **Waiting for fixture**, **Deferred with reason**, or **Open investigation** as applicable. Preserve each entry's stock evidence label. A fix batch is complete when its tested routes pass and the full diff contains only approved changes. The final review should make remaining investigations and fixture gaps clear.

## Issue coverage index

The tables mirror the evidence labels in the issue log. Use them to find the workstream for an observation, then put the disposition and new evidence in the corresponding issue-log entry.


### Execute permission

[Evidence in the issue log](post-migration-issues.md#execute-permission)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/FBlitGUI` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/WHDLoad` | Stock protection verified | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Programs/DOpus/DirectoryOpus` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/TitleShadow` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/SetVNC` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/fixiff` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/OpenDrawer` and `C/WBRun` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `C/OpenURL` and `Prefs/OpenURL` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `WBStartup/ClickNot` and `Tools/Commodities/ToolAlias` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| FileX, JanoEditor and SimpleFind executables and their preferences editors | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Programs/JanoEditor/JanoPrefs` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Programs/ABackup/ABackup` and `Programs/SuperDuper/SetTDDelay` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Prefs/ABackup` from the ABackup main window | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Programs/TSgui/TSgui`, `C/TransADF` and `C/UnADF` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |

### Configuration and hardware

[Evidence in the issue log](post-migration-issues.md#configuration-and-hardware)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| EaglePlayer 2.06 | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| ACDPlay 1.6 | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| A1200/68030 Workbench startup in WinUAE | Reproduced on stock | [PM-08](#pm-08-hardware-performance-and-external-peers) |

### Commodity shortcut

[Evidence in the issue log](post-migration-issues.md#commodity-shortcut)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| ToolAlias and ToolsMenu share Control+Alt+T | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |

### Workbench ARexx launch

[Evidence in the issue log](post-migration-issues.md#workbench-arexx-launch)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| MagicMenuPrefs and SimpleFind Workbench ARexx launch | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |

### SimpleFind startup paths

[Evidence in the issue log](post-migration-issues.md#simplefind-startup-paths)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| SimpleFind preferences, help and logo lookups | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |

### Workbench tools

[Evidence in the issue log](post-migration-issues.md#workbench-tools)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Tools/CharMap`, `Tools/Commodities/NewMode` and `Tools/Commodities/PowerSnap` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Tools/Commodities/NewMode` | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| `Tools/Commodities/PowerSnap` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |

### Image datatype display

[Evidence in the issue log](post-migration-issues.md#image-datatype-display)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| ILBM and PCX shared-screen palette differences | Reproduced on stock | [PM-02](#pm-02-unexplained-comparison-differences) |
| Targa and TIFF shared-screen palette differences | Reproduced on stock | [PM-02](#pm-02-unexplained-comparison-differences) |

### Disk image tools

[Evidence in the issue log](post-migration-issues.md#disk-image-tools)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| UnADF 1.2, raw FFS extraction | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| UnADF 1.2, gzip input | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| TransADF 4.0.46 guide | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| `C/rawread` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus 4.16 ADF and Raw Read actions | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| rawread output suffix | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| FMSsys MountFMS | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| Directory Opus FMS mount action | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| EjectADF 1.0 shortcut | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |

### Storage and PC Cards

[Evidence in the issue log](post-migration-issues.md#storage-and-pc-cards)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Tools/SCSIMounter` and `C/CardPatch` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| SCSIMounter default `scsi.device` | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| SCSIMounter with an RDB no-automount partition | Reproduced on stock | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| PCMCIA hardware | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| `C/CardReset` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| CardReset PC Card coverage | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |

### WinUAE and installer transport

[Evidence in the issue log](post-migration-issues.md#winuae-and-installer-transport)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| WinUAE 4.10.1 custom PFS3AIO smoke restart | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Batch 23 PFS standard smoke logging | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| WinUAE 4.10.1 smoke profiles | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Reference UnZip helper | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Batch 24 guest script line endings | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Batch 25 WinUAE menu input | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Batch 25 Gayle sampler scheduling | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| WinUAE 4.10.1 screenshot drawer | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |

### Batch 26 networking

[Evidence in the issue log](post-migration-issues.md#batch-26-networking)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Internet/MiamiDx/MiamiDx` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| cnet and 3c589 PC Card coverage | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| MiamiDx with the local SLIRP fixture | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| Batch 26 WinUAE card insertion and ARexx selection | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |

### Batch 27 host transfer and MIME

[Evidence in the issue log](post-migration-issues.md#batch-27-host-transfer-and-mime)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Programs/Amiga Explorer/AExplorer` and `C/DoMIME` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| DoMIME configuration | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help), [PM-06](#pm-06-dependencies-and-version-candidates) |
| Amiga Explorer connection coverage | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |
| asyncio WarpOS coverage | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage), [PM-08](#pm-08-hardware-performance-and-external-peers) |
| Vanilla Workbench readiness helper | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |

### Batch 28 virus checking

[Evidence in the issue log](post-migration-issues.md#batch-28-virus-checking)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Programs/VirusZ/VirusZ` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus **AntiVirus** and `Programs/DOpus/c/DOpusRT` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| VirusZ scan coverage | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| WinUAE guest input and reset | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |

### Batch 29 archive frameworks

[Evidence in the issue log](post-migration-issues.md#batch-29-archive-frameworks)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `Programs/Voodoo-X/Voodoo-X`, eight `C/xad*` and seven `C/xfd*` commands | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `Locale/Help/english/xad/xadmaster.guide.info` | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| Tools menu **Unarchiver** | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| Archive and depacker coverage | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| WinUAE automation | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| WBDock **Voodoo-X** | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |

### Batch 30 Amiga archive commands

[Evidence in the issue log](post-migration-issues.md#batch-30-amiga-archive-commands)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/LhA`, `C/LZX` and `C/DMS` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus archive double-click and `Programs/DOpus/c/DOpusRT` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Workbench `def_dms.info` | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| DMS `VIEW` archive date | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| WinUAE install readiness and disk prompts | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |

### Batch 31 archive commands

[Evidence in the issue log](post-migration-issues.md#batch-31-archive-commands)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/Zip`, `C/unzip` and `C/unrar` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus `DOpusRT` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| UnRAR ixemul dependency | Reproduced on stock after enabling execution in RAM | [PM-06](#pm-06-dependencies-and-version-candidates) |
| `Reference:UnZip` and warm reset | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Exploratory Zip diagnostic | Test environment | [PM-03](#pm-03-data-integrity-and-command-results) |

### Batch 32 tape and compression commands

[Evidence in the issue log](post-migration-issues.md#batch-32-tape-and-compression-commands)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/tar`, `C/UnTAR` and `C/gzip` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus TAR and GZIP filetypes | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| gzip ixemul dependency | Reproduced on stock after enabling execution in RAM | [PM-06](#pm-06-dependencies-and-version-candidates) |
| UnTAR epoch date | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| TAR RAM paths and Voodoo-X extraction focus | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Optional TSgui GZIP route and archive format coverage | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 33 legacy archive commands

[Evidence in the issue log](post-migration-issues.md#batch-33-legacy-archive-commands)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/arc`, `C/UnARJ` and `C/zoo` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus ARC, ARJ and ZOO double-click | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Workbench default icon for ARC, ARJ and ZOO | Reproduced on stock | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| ARJ dates | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| Workbench smoke setup | Test environment | [PM-01](#pm-01-winuae-and-installer-harness) |
| Sequential Voodoo-X ZOO then ARJ extraction | Comparison difference | [PM-02](#pm-02-unexplained-comparison-differences) |

### Batch 34 archive and compression helpers

[Evidence in the issue log](post-migration-issues.md#batch-34-archive-and-compression-helpers)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/exe2arc` and `C/HackProPack` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| HackProPack result code | Reproduced on stock | [PM-03](#pm-03-data-integrity-and-command-results) |
| XPK LHLB, EaglePlayer and XFD follow-up | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 35 executable compression libraries

[Evidence in the issue log](post-migration-issues.md#batch-35-executable-compression-libraries)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| PPLoadSeg020 startup and direct Shell launch | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| PowerPacker version fields | Reproduced on stock | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| XPK method and fallback coverage | Verified on both copies | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 36 patching and executable utilities

[Evidence in the issue log](post-migration-issues.md#batch-36-patching-and-executable-utilities)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| disassembler.library 40.12 and CrM.library 4.30 | Verified on both copies | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| VirusZ, EaglePlayer and optional library routes | Test environment | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 37 GUI and preference helpers

[Evidence in the issue log](post-migration-issues.md#batch-37-gui-and-preference-helpers)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/Gui` and `C/Gui4Cli` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| GTLayout and ReqTools | Verified on both copies | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 38 Workbench support libraries

[Evidence in the issue log](post-migration-issues.md#batch-38-workbench-support-libraries)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/WBRun` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| PM 37.8 | Verified on both copies | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| ScreenNotify 1.2 | Verified on both copies | [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 39 input and screen utilities

[Evidence in the issue log](post-migration-issues.md#batch-39-input-and-screen-utilities)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/AmigaKeyRemapper` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| `WBStartup/Copper-Demon` | Verified on both copies | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 40 icon tools

[Evidence in the issue log](post-migration-issues.md#batch-40-icon-tools)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| Workbench CopyIcon | Verified on both copies | [PM-03](#pm-03-data-integrity-and-command-results), [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |
| CopyIcon and ProcessIcon Shell | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Directory Opus Icon Info | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |

### Batch 52 NewMeter and TinyMeter

[Evidence in the issue log](post-migration-issues.md#batch-52-newmeter-and-tinymeter)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| WBStartup NewMeter 1.431 CPU gauge | Reproduced on stock | [PM-06](#pm-06-dependencies-and-version-candidates) |
| Optional TinyMeter 4.31 settings | Verified on both copies | [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |

### Printing

[Evidence in the issue log](post-migration-issues.md#printing)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| Printer, PrinterGfx, PrinterPS and PrintFiles | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |

### Devices and datatypes

[Evidence in the issue log](post-migration-issues.md#devices-and-datatypes)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| FAXX, LJPG, NAIL and SVG descriptors | Reproduced on stock | [PM-06](#pm-06-dependencies-and-version-candidates) |
| Storage monitor and mount routes | Test environment | [PM-08](#pm-08-hardware-performance-and-external-peers) |

### Batch 55 Workbench settings and shared assets

[Evidence in the issue log](post-migration-issues.md#batch-55-workbench-settings-and-shared-assets)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| Installed Processfile local TXT and HTML | Verified and reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection), [PM-05](#pm-05-shipped-configuration-icons-shortcuts-and-help) |
| Workbench preferences and default icons | Verified on both copies | [PM-02](#pm-02-unexplained-comparison-differences), [PM-07](#pm-07-optional-routes-and-compatibility-coverage) |

### Batch 56 startup and installer operations

[Evidence in the issue log](post-migration-issues.md#batch-56-startup-and-installer-operations)

| Observation | Evidence status | Workstream |
| --- | --- | --- |
| `C/FBlitGUI` and `C/TitleShadow` | Reproduced on stock | [PM-04](#pm-04-shipped-launch-paths-and-execute-protection) |
| Rebuilt Workbench palette and Directory Opus | Reproduced on stock | [PM-02](#pm-02-unexplained-comparison-differences) |
