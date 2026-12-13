# Workbench launch helper verification

Batch 10 in `25d57d1` maps nine installed files across three manifests. Each file has Amiga protection mask 2 and an empty comment. The package builder verified every mapping on its transport, the stock installation and the fresh rebuilt installation. [OpenDrawer manifest](../../../../packages/opendrawer.json) [WBRun manifest](../../../../packages/wbrun.json) [OpenURL manifest](../../../../packages/openurl.json) [Installed inventory](../../installed-additions.json)

## Release and installed ownership

| Installed path | Stock identification and source |
| --- | --- |
| `C/OpenDrawer` | Juergen Reinert's OpenDrawer 0.1, 13 November 1999. Matches `OpenDrawer/OpenDrawer` from his Aminet archive. |
| `C/WBRun` | WBRun 2.2, 21 April 1995. Matches `WBRun/WBRun` from the publisher's BrowserII 3.03 fix. |
| `Locale/Help/english/WBRun.doc` | Matches `WBRun/WBRun.doc` from the same fix. The older `WBRun.lha` contains 1.3 and 2.0. |
| `C/OpenURL` | OpenURL 7.18, 16 January 2018, OS3/m68k. Matches `OpenURL/C/AmigaOS3/OpenURL`. |
| `Libs/openurl.library` | OpenURL library 7.18 of the same build. Matches `OpenURL/Libs/AmigaOS3/openurl.library`. |
| `Prefs/OpenURL` | OpenURL-Prefs 7.18 of the same build. Matches `OpenURL/Prefs/AmigaOS3/OpenURL`. It uses MUI 3.8 or later. |
| `Locale/Help/english/OpenURL.guide` | Matches `OpenURL/OpenURL.guide` in the 7.18 archive. |
| `Prefs/OpenURL.info` | The checked BCWB icon is 1,982 bytes. The upstream OS3 icon is 11,024 bytes and has different contents. |
| `Prefs/Env-Archive/OpenURL.prefs` | The checked BCWB profile is 7,706 bytes. The archive supplies no corresponding saved profile. All six saved browser entries have their disabled bit set. |

[Aminet archives and member SHA-256 results](../archive-comparison.json)

- Directory Opus's shipped configuration sends `C:Opendrawer {s}` through its directory action. Directory Opus owns that configuration. MUI owns the unrelated `OpenDrawerWin98.ilbm` asset. OpenDrawer uses the running Workbench and its archive documents AmigaOS 3.5 as the minimum.
- WBRun takes a Shell command line and starts a tool with Workbench startup arguments. The package's archive also includes the exact installed 23,852-byte `Libs/parm.library` 13.6 (30 March 1995). BetterWB disks 1, 3 and 4 repeat the matching command, shared library and document. The stock inventory adds no ParM handler in `L:`. Batch 38 retains the shared library work. iGame's installed binaries refer to both launchers. Its 2.4.6 source selects WBLoad when both commands exist, so directly invoking WBRun exercises the older launch path on AmigaOS 3.2.2.1. [iGame launch source](https://github.com/MrZammler/iGame/blob/v2.4.6/src/funcs.c#L523-L543)
- The shared BCWB startup sequence copies ENVARC to RAM and assigns it to `ENV:`, starts RexxMast and adds `SYS:Rexxc` to the path. Stock `Processfile.rexx` dispatches local HTML via the OpenURL command, and the SimpleFind guide invokes `C:OpenURL` for its links. WHDLoad uses the library for links in its requesters, and Voodoo-X uses it for URL and mail actions. Their files and the shared MUI tree keep their existing owners. [Startup sequence](../../../../src/BestClassicWB/BCWB_Files/S/Startup-sequence) [Processfile](../../../../src/BestClassicWB/BCWB_Files/Rexxc/Processfile.rexx)
- The stock distribution installer copies the payload and makes no launcher-specific changes. OpenDrawer's archive icons and readme, OpenURL's extra architectures, translation catalogues, development files and installer are absent from the installed batch.

## Distribution and fresh installation

The final build verified all 3,459 published ZIP files, including their layout and ZIP attributes. The catalogue supplied 1,713 files. The mounted `Reference:BCWB.zip` and final ZIP both hashed to `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The final ledger traces all nine mappings to their pinned inputs.

WinUAE 4.10.1 booted a SHA-256-checked vanilla AmigaOS 3.2.2.1 copy and mounted the build and UnZip on read-only `Reference:`. The stock installer ran via `Execute Reference:Install`, confirmed completion and rebooted to Workbench. WinUAE then closed to flush the disk. The installed `OS3.2` volume matched stock across all 8,689 paths, contents, protection masks and comments. The comparison traced 3,813 added or changed paths relative to vanilla. Modification times are excluded by the existing parity comparison. [Installer confirmation](install-confirmation-ready.png) [Installer completion](installer-finished-check.png) [Rebooted Workbench](rebooted-workbench.png) [Final source ledger](final-build/BestClassicWB.sources.json) [Full parity report](installed-parity.json)

## Offline runtime

The rebuilt and stock control smoke images booted the A1200 68020 NoFPU profiles with both `sana2=false` and `bsdsocket_emu=false`. The runner checked the installed versions and saw the 7,706-byte OpenURL profile in `ENV:`. The smoke images remained byte-identical to their respective starting hardfiles.

| Entry point and fixture | Rebuilt and stock result |
| --- | --- |
| `C:OpenDrawer RAM:Batch10Drawer` | Shell reported `file is not executable` and returned 10. |
| `C:WBRun SYS:Utilities/MultiView Reference:WBRunFixture.guide` | Shell reported `file is not executable` and returned 10. |
| `C:OpenURL RAM:Batch10.html FILE NOLAUNCH NOSHOW NOFRONT` | Shell reported `file is not executable` and returned 10. The guest reported `openurl.library 7.18`. |
| Installed `Processfile.rexx` on the local HTML fixture | The script reached the OpenURL command and logged its execute error and command return 10. The ARexx wrapper itself returned 0. |
| OpenURL Preferences through the installed Workbench icon | Workbench accepted the icon-open request with return 0 and displayed the Prefs drawer. The editor did not appear. |

[Rebuilt command failures](smoke-openurl.png) [Stock command failures](stock-openurl.png) [Rebuilt Prefs attempt](smoke-completed.png) [Stock Prefs attempt](stock-completed.png) [Rebuilt logs](smoke-results/smoke/) [Stock logs](smoke-results/stock-smoke/)

A separate rebuilt diagnostic copy enabled execution on the three commands and OpenURL Preferences. OpenDrawer returned 0 and opened `Batch10Drawer` in Workbench. WBRun returned 0 and MultiView displayed the local AmigaGuide supplied as a Workbench argument. [OpenDrawer result](diagnostic-drawer.png) [WBRun result](diagnostic-wbrun.png)

The diagnostic runner used a RAM-only copy of the stock OpenURL profile with its `IBrowse` entry enabled. The OpenURL command returned 0 and sent `GOTOURL "file://localhost/RAM Disk:Batch10.html"` to the local IBROWSE ARexx fixture. The installed Processfile script sent its normal `SHOW`, `SCREENTOFRONT` and `GOTOURL` sequence for the same file. Opening the installed preferences icon displayed the MUI editor and the RAM profile. The disk comparison found only the four execute-protection changes, from 2 to 0. Scope covered local dispatch and opening the editor. Real browser rendering, mail and FTP dispatch, saving settings, and the Directory Opus, iGame, WHDLoad and Voodoo-X interfaces were outside this smoke run. [ARexx messages](smoke-results/diagnostic/browser.txt) [Preferences editor](diagnostic-prefs-workbench.png) [Diagnostic disk comparison](diagnostic-diff.json)

## Reproduce from the checkout

Use the existing Windows package environment and the Amiga LZX CLI on PATH. Use fresh output names for repeat builds.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/launch-helpers'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'opendrawer', 'wbrun', 'openurl') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Give the install profile a fresh vanilla hardfile and mount the rebuilt ZIP as `Reference:BCWB.zip` on the read-only host mount. From Workbench, execute `Execute Reference:Install`, answer Y, reboot when the installer finishes, and close WinUAE. Test runtime on separate copies with the saved offline profiles. Use the Workbench Execute requester to run `Execute Reference:RunSmoke` on the rebuilt and stock copies and `Execute Reference:RunEnabled` on the diagnostic copy. [Install profile](install.uae) [Guest installer](media/Install) [Smoke runner](smoke-media/RunSmoke) [Diagnostic runner](smoke-media/RunEnabled) [Guest checks](smoke-media/Check) [WinUAE keyboard and screenshots](winuae-ipc.ps1)

```powershell
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB-recheck.sources.json" --report "$batch/rebuilt/parity-recheck.json"
foreach ($id in 'opendrawer', 'wbrun', 'openurl') {
    & $python tools/package.py verify $id --hardfile "$batch/rebuilt/installed.hdf"
}
& $python tmp/baseline/update_package_coverage.py
```

[Run inputs](run-inputs.json) [Package coverage](../../package-coverage.json)
