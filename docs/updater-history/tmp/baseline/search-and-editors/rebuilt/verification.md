# Batch 19 search and editor verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The three manifests cover 177 files and 26 drawers. Three pinned archives supply 148 installed files. The 27 stock icons and two settings files use checked BCWB inputs. All 177 files retain protection mask 2. All 26 drawers retain mask 0. Existing file and drawer comments are empty. [Archive and member comparisons](../archive-comparison.json) [Installed inventory](../../installed-additions.json) [Package coverage](../../package-coverage.json)

| Package | Installed paths | Files from archive | Checked BCWB files | Drawers |
| --- | --- | ---: | ---: | ---: |
| FileX 2.7a | Complete `Programs/FileX` tree and drawer icon | 37 | 12 | 13 |
| JanoEditor 1.01d | Complete `Programs/JanoEditor` tree and drawer icon, plus `Prefs/Env-Archive/JanoEditor.prefs` | 108 | 12 | 12 |
| SimpleFind 2.5 | Complete `Programs/SimpleFind` tree and drawer icon, plus `Prefs/SimpleFindPrefs`, its icon and `Prefs/SimpleFind.prefs` | 3 | 5 | 1 |

## Sources and package boundaries

- FileX uses the Aminet 2.7a archive, whose four CPU builds identify as 2.7 (12 June 2014). The installed default and the explicit 68020 build hash to the same `FileX.68020` member. The 68000, 68040 and 68060 builds each match their respective archive members. The archive supplies the installed ARexx examples, locale catalogs and sources, text manuals, English AmigaGuides and release readme. The checked BCWB files preserve the 12 installed icons, including the five executable icons with their literal tooltypes. Neither of the two earlier Aminet archives supplies the stock executables. FileX can use `Libs/reqtools.library` 38.1436 for optional requesters and `rexxsyslib.library` for its ARexx port. ReqTools stays with queue item 37. The clean installed inventory contains zero FileX preferences and command settings under ENVARC. [FileX archive](https://se.aminet.net/disk/moni/FileX-68K.lha) [FileX manifest](../../../../packages/filex.json)
- The Amiga JanoEditor archive supplies both binaries, including the editor built for mc68020 and dated 22 December 2002. It supplies all three guides, the language catalogs and catalog installation files, and the complete installed source tree, including the JanoPrefs and JanoSyntax sources. The MorphOS executables differ. The 11 installed icons use checked BCWB inputs, along with the 198-byte `ENVARC:JanoEditor.prefs`. The settings include courier.font and helvetica.font at 13 pixels and `T:JanoRecentFiles`. The editor checks its drawer before ENVARC and the system assigns `T:` to `RAM:T`. Both components use system ASL, GadTools, IFFParse, Intuition, and related libraries. The installed accented catalog names retain their exact on-disk spelling for both editor trees. [Amiga archive](https://se.aminet.net/text/edit/JanoEditor.lha) [MorphOS archive](https://se.aminet.net/text/edit/JanoEditor_MOS.lha) [JanoEditor manifest](../../../../packages/janoeditor.json)
- Aminet CD 30 preserves the exact SimpleFind and SimpleFindPrefs binaries dated 14 January 1999 and the English AmigaGuide dated 29 December 1998. The separate 22 January bug-fix binary and the MUI-based SimpleFind3 release differ. The checked BCWB files supply all four icons and the 630-byte saved IFF profile. The application icon has active MultiView and image settings, with parenthesized PREFSFILE and PREFSPRG examples. The preferences editor icon also leaves its PREFSFILE override unset. The profile sits beside its editor in `SYS:Prefs`, while the application and guide sit together under `Programs/SimpleFind`. The saved profile contains `PROGDIR:Indexfiles`, MultiView, a default search path of `SYS:` and an empty `POPU` list. [CD 30 original archive](https://discmaster.textfiles.com/file/3300/Aminet%2030%20%281999%29%28Schatztruhe%29%5B%21%5D%5BApr%201999%5D.iso/Aminet/util/dir/simplefind.lha) [CD 30 bug fix](https://discmaster.textfiles.com/file/3300/Aminet%2030%20%281999%29%28Schatztruhe%29%5B%21%5D%5BApr%201999%5D.iso/Aminet/util/dir/simplefindupd.lha) [SimpleFind3 archive](https://se.aminet.net/util/dir/simplefind3.lha) [SimpleFind manifest](../../../../packages/simplefind.json)
- SimpleFind references PopupMenu.library for optional results menus, WBStartEmu for external Workbench tasks, OpenURL for Internet links in the guide, and the system GadTools, ASL, AmigaGuide, MultiView and ARexx features. Its optional CTRequest library is absent from stock. The installed `C:LhA` and `C:LZX` commands are separate queue work. Directory Opus's saved configuration and the fourth WBDock item point at the installed SimpleFind executable. These settings and shared files retain their owners. [Installed references](../installed-references.json) [Batch 11 runtime](../../workbench-menus/rebuilt/verification.md#runtime-on-disposable-hardfiles)

## Full rebuild and stock parity

The pinned archive cache verified all manifest sources. Each new manifest built and verified on its own transport hardfile, the stock reference, and the freshly rebuilt hardfile after reboot. The full local build matched all 3,459 published ZIP files and sourced 2,338 from the catalogue. A second build matched both the ZIP SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5` and the source ledger SHA-256 `2744c534908cfa1812debe5c56e6445825f4cc8b2bdae78329c326067c66757`. The batch's install profile mounted that same ZIP and the existing installer and UnZip in the read-only Reference volume. The writable hardfile started as a SHA-256-identical vanilla copy. [Archive pins](archive-check.log) [Manifest checks](package-check.log) [Build](build.log) [Repeat build](repeat-build.log) [Source ledger](media/BCWB.sources.json) [Vanilla checksums](vanilla-copy-sha256.txt)

The guest installer reached its completion prompt and the guest rebooted to Workbench. After WinUAE closed, the rebuilt `OS3.2` volume matched all 8,689 stock entries for path spelling, type, content, protection and comment. The report traced 3,813 additions or changes relative to vanilla. Modification times are outside the parity comparison. The reused UnZip helper showed its known missing-`TZ` warning. [Installer prompt](install-confirmation.png) [Completion](install-progress.png) [Rebooted Workbench](rebooted-workbench.png) [Full stock parity](installed-parity.json)

## Workbench smoke checks

Both smoke guests used separate disposable hardfiles with the same A1200 68020 and no FPU. Networking was disabled. The only host mount was the read-only Reference volume. The fixtures lived in RAM and the logs were collected from the disposable hardfiles after WinUAE closed.

| Check | Result and evidence |
| --- | --- |
| FileX | Double-clicking the installed FileX icon opened FileX 2.7 (68020) on both copies. Its `FILEX` ARexx port opened the four-byte RAM fixture, read `41424344`, replaced the second byte, read `415A4344`, and saved a separate RAM file. Both saved files matched the expected bytes and had identical SHA-256. [Rebuilt icon](rebuilt-filex-icon.png) [Stock icon](stock-filex-icon.png) [Rebuilt fixture log](rebuilt-guest-output/filex.log) [Stock fixture log](stock-guest-output/filex.log) |
| JanoEditor | The installed icon opened a new text window on both copies. Amiga+O opened the RAM file, typing added `edited ` before the existing line, and Amiga+W saved it. A disposable rebuilt recheck passed the same file to the editor through WBLoad and copied the saved RAM file out for byte comparison. [Rebuilt editor](rebuilt-jano-icon.png) [Stock editor](stock-jano-icon.png) [Rebuilt Save](rebuilt-jano-fixture-saved.png) [Stock Save](stock-jano-fixture-saved.png) [Recheck saved text](rebuilt-guest-output/jano-edited.txt) [Stock saved text](stock-guest-output/jano-edited.txt) [Recheck disk comparison](jano-recheck-diff.json) |
| JanoPrefs | The standalone icon opened the rebuilt editor with `ENVARC:JanoEditor.prefs` in its title and the stored tab width of eight. The in-editor Settings > General prefs shortcut gave `JanoPrefs: file is not executable` and return code 10 on both copies. [Standalone preferences](rebuilt-janoprefs-icon.png) [Rebuilt General prefs error](rebuilt-jano-general-prefs.png) [Stock General prefs error](stock-jano-general-prefs.png) |
| SimpleFind | Double-clicking the installed icon opened the search window on both copies. ARexx set `RAM:Batch19` and `target.txt`. The Start Search button searched a fixture containing the target, a decoy text file and the editor files. The results window and ARexx confirmed exactly one hit, `RAM Disk:Batch19/target.txt`. [Rebuilt icon](rebuilt-find-icon.png) [Stock icon](stock-find-icon.png) [Rebuilt result](rebuilt-find-result.png) [Stock result](stock-find-result.png) [Rebuilt fixture log](rebuilt-guest-output/find.log) [Stock fixture log](stock-guest-output/find.log) |

SnoopDos recorded SimpleFind opening `popupmenu.library` with minimum version 5 on both direct icon launches. The traces also show the failed optional CTRequest open, a failed read of `PROGDIR:SimpleFind.prefs`, failed startup help lookups under the program's expected `Help` and shared `HELP:` paths, and a missing `PROGDIR:Logos/SimpleFindDog.ilbm` lock. BCWB ships the profile beside its preferences editor and the guide beside the application. The trace covers startup lookups. Batch 11 covers the WBLoad route and its library probe. [Rebuilt trace](rebuilt-guest-output/consumer.log) [Stock trace](stock-guest-output/consumer.log) [Batch 11 evidence](../../workbench-menus/rebuilt/verification.md#runtime-on-disposable-hardfiles)

Direct Shell calls to the three tools and both preference editors gave `file is not executable` and returned 10 on both copies. Workbench double-click opened all three applications at the shipped mask. This resolves the pending direct-click comparison for SimpleFind from Batch 11's Workbench ARexx test. [Rebuilt Shell](rebuilt-smoke-complete.png) [Stock Shell](stock-shell-errors.png) [Issue log](../../../docs/post-migration-issues.md)

The stock and rebuilt smoke disk comparisons found no changes to existing paths. New paths consisted of the smoke evidence drawer and files and `Programs/SimpleFind/Indexfiles`, which SimpleFind created on first run. Smoke scope covered the default FileX CPU build, one fixture per application, and startup path and library observations for SimpleFind. [Rebuilt disk comparison](rebuilt-smoke-diff.json) [Stock disk comparison](stock-smoke-diff.json) [Fixture validation](smoke-validation.log)

## Reproduce the build

Run from the repository root in PowerShell with the existing package environment, 7-Zip and the Amiga LZX CLI on PATH. Use unused output filenames.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/search-and-editors/rebuilt'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'filex', 'janoeditor', 'simplefind') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/BCWB-recheck.zip"
```

Use the existing install profile as a template and set its writable hardfile to a fresh copy of the vanilla image. Mount the newly built ZIP as `Reference:BCWB.zip` with the same installer wrapper and UnZip. Execute `Reference:Install`, answer Y, reboot to Workbench and close WinUAE before comparing the installed image and the corresponding source ledger.

```powershell
$installed = "$batch/installed-recheck.hdf"
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/BCWB-recheck.sources.json" --report "$batch/parity-recheck.json"
foreach ($id in 'filex', 'janoeditor', 'simplefind') {
    & $python tools/package.py verify $id --hardfile $installed
}
& $python tmp/baseline/update_package_coverage.py
```

[Install profile](install.uae) [Rebuilt smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Guest fixtures](smoke-media/) [WinUAE input](Smoke-Input.ps1) [Smoke output extraction and disk comparison](collect-smoke.py) [Input and evidence hashes](run-inputs.json)
