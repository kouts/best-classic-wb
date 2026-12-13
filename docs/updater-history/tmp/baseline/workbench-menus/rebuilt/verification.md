# Workbench menu verification

Batch 11 in local commit `26b62e3` maps 11 installed files. Seven use exact archive members. Four use the checked BCWB payload. Each file has Amiga protection mask 2 and an empty comment. The package builder verified each file on its transport and on the stock hardfile. [Installed inventory](../../installed-additions.json) [Archive SHA-256 comparison](../archive-comparison.json)

| Installed path | Checked input |
| --- | --- |
| `WBStartup/MagicMenu` | `MagicMenu` in `MagicMenu_2.35.lha`. Identifies as 2.35 (20 March 2002), 020+/PPC fat binary. |
| `Prefs/MagicMenuPrefs` | `MagicMenuPrefs` in the same archive. Identifies as 2.35 (19 March 2002). |
| `Locale/Help/english/MagicMenu.guide` | `MagicMenu/MagicMenu.guide` in `MagicMenu_II.lha`. This 2.30 guide also matches the local BestWB 1.3 disk 3 ZIP and the separately checked BestWB Locale archive. The 2.35 guide differs. |
| `WBStartup/MagicMenu.info` | BCWB icon with `STARTPRI=60`, `DONOTWAIT`, `CX_POPUP=NO` and parenthesized `CX_POPKEY`. |
| `Prefs/MagicMenuPrefs.info` | BCWB tool icon, 1,318 bytes. The manifest preserves the complete icon bytes. |
| `Prefs/Env-Archive/MagicMenu.prefs` | BCWB's 874-byte text preferences. The patch and keyboard control are enabled, the keyboard shortcut is `ramiga space`, and pull-down transparency is enabled. Stock startup exposes the preferences through `ENV:`. |
| `WBStartup/ToolsMenu` | `ToolsMenu/ToolsMenu` in the archived Aminet 1.10.2 release (20 September 2019). BestWB 1.3 disk 6 contains the same executable. |
| `Locale/Help/english/ToolsMenu.txt` | `ToolsMenu/Readme` in the archived 1.10.2 release. BestWB 1.3 disk 3 contains the same English text. |
| `WBStartup/ToolsMenu.info` | BCWB icon (3,222 bytes, versus upstream's 567). Active tooltypes include `DONOTWAIT` and `CX_POPUP=NO`, with the priority and commodity hotkey parenthesized. The menu definitions retain their literal delimiters and order. |
| `Libs/popupmenu.library` | `popupmenu.library` in `pmlib020.lha`. It identifies as the 68020 10.8.6 build (27 January 2001) and matches EaglePlayer's bundled 68020 member. The generic binary in `pmuser.lha` differs. |
| `Locale/Help/english/pmlib020.readme` | `pmlib020.readme` inside the standalone archive. The separately served Aminet description has a different Aminet header. |

The ToolsMenu icon adds File Manager (`SYS:Programs/DOpus/DirectoryOpus`), File Viewer (`SYS:Utilities/MultiView`), Text Editor (`SYS:Tools/TextEdit`), Unarchiver (`SYS:Programs/Voodoo-X/Voodoo-X`) and Help (`SYS:System/Help`). The AmigaOS `WBStartup/MenuTools` executable (2,711 bytes, separate from `WBStartup/ToolsMenu`) is moved to `Tools/Commodities/MenuTools` and the distribution overlays the BCWB replacement `Tools/Commodities/MenuTools.info`. Those exact paths remain part of the stock installer and payload. [Decoded icons](../icons.txt) [Stock installer](../../../../src/BestClassicWB/BCWB)

Directory Opus 4.16 documents its optional disk-name pop-up. SimpleFind documents a results pop-up and a `NOPOPUPMENU` switch for itself and its preferences editor. BWin.mcc and both installed EagleAMPGui engine builds contain a reference to `popupmenu.library`. Their existing ownership stays with their respective packages or migration work. MagicMenu uses its own Intuition menu patch. The shared library package consists of the 68020 library and the English readme.

[MagicMenu manifest](../../../../packages/magicmenu.json) [ToolsMenu manifest](../../../../packages/toolsmenu.json) [PopupMenu manifest](../../../../packages/popupmenu.json) [EaglePlayer evidence](../../audio-players/eagleplayer-evidence.json)

## Fresh installation

The full builder verified all 3,459 published ZIP files and used 1,724 catalogue mappings. The mounted ZIP and the final ZIP both hashed to `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. WinUAE 4.10.1 started with a verified byte-for-byte copy of the vanilla AmigaOS 3.2.2.1 hardfile. The host directory for `Reference:` was read-only and supplied the final ZIP and existing Amiga UnZip. The guest ran `Execute Reference:Install`, completed the stock script, then rebooted into Workbench. [Build log](build.log) [Source ledger](final-build/BestClassicWB.sources.json) [Guest installer prompt](install-ready.png) [Guest installer completion](installer-finished-check.png)

With WinUAE closed, the comparison matched the stock `OS3.2` label and all 8,689 installed paths, contents, protection masks and comments. It traced 3,813 paths added or changed relative to the vanilla hardfile. The parity comparison excludes modification times. All three manifests also verified on the fresh hardfile. Coverage now includes 1,724 files and 205 drawers across 30 entries, with zero ownership overlaps. [Rebooted Workbench](rebooted-workbench.png) [Full installed parity report](installed-parity.json) [Package coverage](../../package-coverage.json)

## Runtime on disposable hardfiles

The rebuilt and stock smoke profiles use an A1200 68020 with no FPU, with `sana2=false` and `bsdsocket_emu=false`. WinUAE mounted the guest scripts read-only as `Reference:` and wrote their logs to a separate `SmokeResult:` host drawer.

- On the rebuilt copy, Right Amiga+Space displayed the Workbench menu bar. Holding the right button below the title bar displayed MagicMenu's pop-up at the pointer. Moving to Tools revealed File Manager, File Viewer, Text Editor, Unarchiver and Help in their installed order. With the saved sticky-button mode, a left click selected Text Editor, which opened the stock TextEdit application. [Keyboard activation](smoke-magic-keyboard.png) [MagicMenu pop-up](smoke-right-held.png) [Tools menu](smoke-tools-settled.png) [Text Editor selected](smoke-tools-item.png) [TextEdit started](smoke-textedit-after.png)
- The rebuilt guest returned the embedded versions for the three executables and the 68020 library. The 874-byte `ENV:MagicMenu.prefs` copy matched the installed settings by SHA-256. The guest probe called Exec `OpenLibrary("popupmenu.library", 10)`, checked `lib_Version == 10` and `lib_Revision == 8` on the returned base, closed it and returned 0. The file's longer identification string is 10.8.6. [Guest checks](smoke-media/Check) [Probe source](make-probe.py) [Rebuilt output](smoke-results/smoke/popup-probe.txt)
- `WBLoad SYS:Prefs/MagicMenuPrefs` opened the 2.35 preferences screen with the saved sticky pull-down and pop-up modes, pull-down transparency, and frames and shadows. The test displayed the preferences without saving. [Preferences screen](smoke-wbload-prefs.png)
- `WBLoad SYS:Programs/SimpleFind/SimpleFind` opened the installed consumer. Searching `SYS:` with the default blank pattern populated the results. SnoopDos logged `SimpleFind OpenLib popupmenu.library Ver 5 OK` on a repeat Workbench launch. Version 5 is the minimum requested by SimpleFind. The result window's right button brought up its application menu through MagicMenu, and holding Alt bypassed MagicMenu to show the normal Intuition menu. The installed SimpleFind settings contain an empty `POPU` list. The right-button smoke therefore exercised the application menu, and the SnoopDos trace records the library load. [Search result window](smoke-simplefind-search.png) [MagicMenu view](smoke-simplefind-popup.png) [Alt bypass](smoke-simplefind-alt-popup.png) [SnoopDos trace](smoke-results/smoke/consumer.log)
- The rebuilt smoke copy added one application-created drawer, `Programs/SimpleFind/Indexfiles`, during the check. Its comparison to the verified installed image found no removed paths or changed existing entries. [Rebuilt smoke disk comparison](smoke-diff.json)

On both copies, the Workbench ARexx `ICON ... OPEN` requests for MagicMenuPrefs and SimpleFind returned 0 and displayed their drawers. The corresponding editors did not appear through that entry point. `WBLoad` displayed both applications with the existing stock protection on both disks. The stock control also showed the five Tools entries in keyboard mode and opened TextEdit when Text Editor was selected. The control repeated the SimpleFind search and right-button behavior, including the Alt bypass. Its Exec probe and SnoopDos trace repeated the successful library opens. Its only installed-entry difference after the run was the same new SimpleFind index drawer. [Stock icon-open control](stock-icon-open-control.png) [Stock MagicMenuPrefs](stock-wbload-prefs.png) [Stock Tools menu](stock-tools-keyboard.png) [Stock TextEdit](stock-textedit-settled.png) [Stock SimpleFind menu](stock-simplefind-popup.png) [Stock SimpleFind Alt bypass](stock-simplefind-alt-popup.png) [Stock SnoopDos trace](smoke-results/stock-smoke/consumer.log) [Stock smoke disk comparison](stock-smoke-diff.json)

Runtime scope covered normal Workbench startup, the rendered menus, one Tools menu action, displaying MagicMenu preferences, the direct library open and a successful SimpleFind consumer open. The other four Tools actions, preference saving and the Directory Opus, BWin.mcc and EaglePlayer library paths were outside this smoke run.

## Reproduce from the checkout

Use the existing package environment and Amiga LZX CLI on PATH. Use fresh output names for repeat builds.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/workbench-menus'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'magicmenu', 'toolsmenu', 'popupmenu') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Mount the rebuilt ZIP as `Reference:BCWB.zip` with the guest installer and UnZip. Start the install profile with a fresh copy of the vanilla HDF, run `Execute Reference:Install` from Workbench, answer Y and reboot Workbench after the completion prompt. Close WinUAE before verifying the image. Replace the installed hardfile placeholder below with the fresh copy used for the retry. [Install profile](install.uae) [Batch 11 guest installer](media/Install)

```powershell
$installed = "$batch/rebuilt/installed-recheck.hdf"
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/rebuilt/BestClassicWB-recheck.sources.json" --report "$batch/rebuilt/parity-recheck.json"
foreach ($id in 'magicmenu', 'toolsmenu', 'popupmenu') {
    & $python tools/package.py verify $id --hardfile $installed
}
& $python tmp/baseline/update_package_coverage.py
```

Use separate rebuilt and stock smoke HDFs with the saved profiles and guest fixtures. Run `Execute Reference:Control` for version, preferences, library probe and ARexx icon-open checks, `Execute Reference:LoadPrefs` for the editor, and `Execute Reference:Trace` for the SimpleFind launch and OpenLibrary trace. The installed Tools menu is accessible with the right button or Right Amiga+Space and the cursor keys. [Rebuilt smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Guest fixtures](smoke-media/) [WinUAE input helper](winuae-ipc.ps1) [Run inputs](run-inputs.json)
