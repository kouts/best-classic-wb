# Shared GUI libraries batch verification

Batch 4 catalogues MUI 3.8, guigfx.library 20.0 and render.library 31.0 in local commit `4cb91ed` on `rearchitecture/v2.1.12-baseline`, based on `ab8670e`. The verified MUI manifest contains 389 files and 54 drawers. guigfx owns two files, and render owns one. The 392 files use protection mask 2 and empty comments. The 54 drawers use mask 0 and empty comments. The independent `igame` manifest records its runtime requirements.

## Stock ownership and upstream inputs

- **MUI.** The `mui` entry owns the full installed tree under `Expansion/MUI`, its drawer icon, and `Prefs/Env-Archive/Sys/def_MUI.info`. This includes MUI and PSI programs, libraries and shared classes, locale data, documentation, graphics, presets, patterns and ARexx helpers. `mui38usr.lha` contributes 312 stock-identical files, including `MUI/Libs/muimaster.library` 19.35. The Windows build uses 7-Zip for the archive because `tar.exe` cannot create its space-only drawer member. `MCC_Guigfx.lha` contributes the installed 68020 Guigfx.mcc 19.2 and its guide. `MCC_HTMLtext.lha` contributes the 68020 class and its prefs module. `MCC_SpeedBar.lha` contributes five installed class files. The 68 checked BCWB files include replacement icons and graphics and stock add-on inputs whose exact archive members are unresolved. [MUI user archive](https://aminet.net/util/libs/mui38usr.lha) [Guigfx class](https://aminet.net/dev/mui/MCC_Guigfx.lha) [HTMLtext](https://aminet.net/dev/mui/MCC_HTMLtext.lha) [SpeedBar](https://aminet.net/dev/mui/MCC_SpeedBar.lha)
- **guigfx.** The installed 43,884-byte `Libs/guigfx.library` reports 20.0 (26 April 2003), SHA-256 `392632cef2b265ce6ff0b0bc70667809efd3592b995d463db7e9fddb352457d5`. The standalone NoFPU archive contains the identical `guigfx.library` and the installed `Locale/Help/english/guigfxlib_nofpu.readme`. The previous EaglePlayer evidence and a new comparison confirm `Eagleplayer_2.06/Libs/68020/guigfx.library` is byte-identical. Aminet's `guigfxlib.lha` supplies 20.1. The compatibility archive kept in the iGame tag supplies 17.1. Both differ from stock. [NoFPU archive](https://aminet.net/dev/misc/guigfxlib_nofpu.lha) [EaglePlayer evidence](../../audio-players/eagleplayer-evidence.json) [iGame compatibility archive](https://github.com/MrZammler/iGame/blob/v2.4.6/guigfx_render_nofpu.lha)
- **render.** The 52,348-byte `Libs/render.library` reports `render.library68020 31.0 (29-jun-2002)`, SHA-256 `a1e9a5df62accdd48b763ea5da701e95e8568b0ecfa4f479906bca8512b1703f`. The checked BCWB input supplies the stock bytes. EaglePlayer's three CPU builds are 32.0, and its 68020 copy is identical to the Aminet `renderlib68k.lha` binary. Aminet `renderlib.lha` contains a 40.8 beta. iGame's historical NoFPU bundle contains a 68020 30.0, and the Guigfx class bundle contains a 68040 30.0. The original 31.0 announcement points to a source archive that could not be retrieved from the linked host. The exact stock binary archive remains unresolved. [Aminet 68k bundle](https://aminet.net/dev/misc/renderlib68k.lha) [Aminet renderlib](https://aminet.net/dev/misc/renderlib.lha) [31.0 announcement](https://www.amiga-news.de/en/news/AN-2002-06-00263-EN.html)

The stock full installer supplies the MUI block in `S/User-Startup`. It assigns `MUI:` to `SYS:Expansion/MUI` and appends `MUI:Libs`, `MUI:Locale` and `MUI:Docs` to `LIBS:`, `LOCALE:` and `HELP:`. The startup script, shared `Expansion`, `Libs`, help, and `Prefs/Env-Archive` drawers, and the two `IGAME.1` files and `VOODOO_X.prefs` in the shared `ENVARC:mui` drawer stay with the existing system payload. The stock path inventory has no guigfx or render handler in `L:`. [Archive-to-stock comparison](../archive-comparison.json) [Source inputs](../source-inputs.json)

The iGame 2.4.6 source requires muimaster.library v19, TextEditor.mcc v15 and NListview.mcc v19. Stock supplies 19.35, 15.27 [020] and 19.71 [020] respectively. iGame tries render.library v30, guigfx.library v17 and Guigfx.mcc v19 at startup. If any open fails, it falls back to MUI's Dtpic class and disables the No GuiGfx setting. Its application defaults hide screenshots and select No GuiGfx. SongPlayer's interface uses MUI, Voodoo-X documents MUI 3.8 and NList/NListtree/SpeedBar requirements, and MiamiDx ships a MUI GUI module. EaglePlayer documents guigfx and render as dependencies for EmpyGUI, EagleAMPGui and QuillUI. [iGame startup source](https://github.com/MrZammler/iGame/blob/v2.4.6/src/iGameMain.c) [iGame settings and screenshot source](https://github.com/MrZammler/iGame/blob/v2.4.6/src/funcs.c)

## Build and WinUAE parity

All three transport hardfiles passed per-package verification on transport, stock and fresh install. The existing iGame manifest also verified all 30 files and 9 drawers on the fresh install. Archive fetching and the upstream report verified the five pinned batch archive hashes. The full build matched all 3,459 shipped files, including 1,374 supplied by the catalogue. The rebuilt ZIP matched the previous local rebuild byte for byte, SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. Coverage now maps 1,374 files and 174 drawers across 15 manifests, with zero ownership overlaps. [Upstream check](../update-report.json) [Source ledger](BestClassicWB.sources.json) [Coverage](../../package-coverage.json)

The stock installer completed in isolated WinUAE 4.10.1 on a fresh copy of the original AmigaOS 3.2.2.1 hardfile. The guest rebooted into BCWB Workbench, then WinUAE closed through `IPC_QUIT`. The rebuilt install matched the stock volume label and all 8,689 paths, file hashes, protection bits and comments. The report traced 3,813 additions or changes from the vanilla system and found zero differences from the stock install. Modification times are excluded under the established parity rules. The parity run and later smoke checks used separate hardfiles. [Installer completion](install-complete.png) [Workbench](workbench.png) [Parity report](installed-parity.json) [Run inputs](run-inputs.json)

## Runtime smoke checks

A 68020 profile with no FPU booted disposable copies of the verified hardfile. The Amiga Shell resolved the stock MUI assign and reported muimaster 19.35, guigfx 20.0 and render 31.0. File version probes reported Guigfx.mcc 19.2, TextEditor.mcc 15.27 [020] and NListview.mcc 19.71 [020]. [Version results](library-results.png)

iGame 2.4.6 opened through WBLoad with the stock settings. On the same smoke disk, the second launch used a temporary application preferences file in ENVARC: with screenshot display and GuiGfx enabled. The stock 160 × 128 iGame ILBM rendered in the configured 112 × 80 preview area. The recorded bytes of the preferences and image were checked after WinUAE closed. MUI Preferences opened through WBLoad. The iGame list was empty and no WHDLoad game was launched. [Stock iGame startup](igame-stock-settings.png) [iGame GuiGfx preview](igame-guigfx.png) [MUI Preferences](mui-preferences.png) [Guest profile](smoke-igame.uae)

## Reproduce from the repository root

Use new output names for paths that already exist.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/shared-gui'
$archives = 'tmp/baseline/distribution-archives'
& $python tools/update_report.py fetch-pinned --archives $archives
foreach ($id in 'mui', 'guigfx', 'render') {
    & $python tools/package.py build $id --archives $archives --output "$batch/$id.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id.hdf"
    & $python tools/package.py verify $id --hardfile tmp/baseline/BCWB-v2.1.12-installed.hdf
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $archives --output "$batch/rebuilt/BestClassicWB.zip"
```

Mount the rebuilt ZIP as `Reference:BCWB.zip` using the read-only host mount in `install.uae`. Boot the profile against a fresh copy of the vanilla hardfile and use Workbench's Execute dialog to run `Execute Reference:Install`. Confirm the installer, reboot to Workbench, and close WinUAE to flush the disk.

```powershell
& $python tools/distribution.py verify-install --clean 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf' --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB.sources.json" --report "$batch/rebuilt/installed-parity.json"
foreach ($id in 'mui', 'guigfx', 'render', 'igame') {
    & $python tools/package.py verify $id --hardfile "$batch/rebuilt/installed.hdf"
}
& $python tools/update_report.py report --output "$batch/update-report.json"
& $python tmp/baseline/update_package_coverage.py
```

