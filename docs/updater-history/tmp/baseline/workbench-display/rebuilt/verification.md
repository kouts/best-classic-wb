# Workbench display and preferences verification

Batch 8 catalogues FText, FullPalette and TitleShadow in `211749b` on `rearchitecture/v2.1.12-baseline` after `b3ecd1d`. The manifests map 16 files and the FullPalette preset drawer. The stock reference supplies literal path spellings, protection bits and comments. All comments in this batch are empty. The installed protection mask is 0 for `C/FText`, `C/FPPrefs` and the preset drawer, and 2 for the other 14 files. [Installed inventory](../../installed-additions.json) [FText manifest](../../../../packages/ftext.json) [FullPalette manifest](../../../../packages/fullpalette.json) [TitleShadow manifest](../../../../packages/titleshadow.json)

## Source comparison

| Package | Verified inputs | Checked BCWB inputs |
| --- | --- | --- |
| FText 1.7 | Rick Pratt's Aminet archive supplies `C/FText` and `Locale/Help/english/FText.ReadMe`. The executable embeds `FText V1.7 (3.10.99)`. | None |
| FullPalette 40.22 | Massimo Tantignone's Aminet archive supplies `Prefs/FullPalette` and `C/FPPrefs`. Each executable separately embeds its own name and 40.22 (9 May 1999). BetterWB disk 5 supplies `ActivateFP.edit` and the one-byte `FullPalette` activation marker. | The editor icon, installed palette and icon, adapted activation script and preset icon. |
| TitleShadow 1.0B | Peter Gordon's 1.0B release supplies `C/TitleShadow`, `Prefs/TitleShadowPrefs` and `Locale/Help/english/TitleShadow.guide`. Both executables report 1.0 (24 September 2001). | The Workbench settings and the preferences icon. The latter matches Uros Lepota's archive icon apart from its saved X and Y positions. |

Pinned SHA-256 values and exact member paths are in the manifests and [archive comparison](../archive-comparison.json). The BetterWB5 ZIP from the HstWB release commit is byte-identical to the ZIP extracted from the publisher's `ICONS31_#5.adf`. The original FullPalette icon and BetterWB preset icon differ from stock. The installed palette differs from the BetterWB and BestWB 16-color profile and the checked IconLib companion profiles. The IconLib companion FPPrefs 40.23 also differs from stock. BestWB supplies different TitleShadow settings and icon bytes. No independent exact source was established for the BCWB palette, its icon, or the modified FullPalette icons and activation script. The catalogue pins them to the checked checkout. [FText](https://aminet.net/util/boot/FText.lha) [FullPalette](https://aminet.net/util/wb/FullPalette22.lha) [BetterWB](https://lilliput.amiga-projects.net/BetterWB.htm) [BestWB](https://lilliput.amiga-projects.net/BestWB.htm) [TitleShadow](https://aminet.net/util/boot/titleshadow.lha)

## Stock startup and installer

- The stock installer copies the payload, then applies `PROTECT +e` to `C:FBlit`, `C:FText` and `C:FPPrefs`. FText needs FBlit 3 or later, Fast RAM and a 68020 or later. The stock startup sequence runs FBlit immediately before FText.
- Startup maps `ENV:` through `ENVARC:`. TitleShadow is requested by `Run >NIL: TitleShadow <>NIL:` before `IPrefs`. `C:FPPrefs` follows `IPrefs` and reads `ENV:Sys/fullpalette.prefs`. TitleShadow reads `ENV:titleshadow.prefs`.
- The legacy BetterWB activation preset remains in `Prefs/Presets/FullPalette`. It directs `Edit` to insert `SYS:Prefs/FPPrefs` around `ConClip`, deletes and replaces the editor and its icon, and copies the marker to `ENVARC:BetterWB`. Stock BCWB already has the editor at `Prefs/FullPalette` and uses `C/FPPrefs`. The expected `Prefs/FPalette`, `Prefs/FPPrefs` and `ENVARC:BetterWB` entries are absent. The fresh install uses the startup sequence shipped with BCWB. The legacy preset was traced statically and left alone during the smoke tests.
- The reviewed stock installation has no FullPalette guide, Italian catalogue or external FullPalette presets, and no TitleShadow guide icon, translated guides or startup stub. Shared `S/Startup-sequence`, the BCWB installer, and general Prefs, Env-Archive and Locale drawers retain existing ownership. [Installer](../../../../src/BestClassicWB/BCWB) [Startup-sequence](../../../../src/BestClassicWB/BCWB_Files/S/Startup-sequence)

## Full distribution

The package builder verified each transport, the stock reference hardfile and the fresh installed hardfile. The full build checked 3,459 published files, including 1,691 supplied by the catalogue. The ZIP SHA-256 is `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The final source ledger includes the BetterWB inputs. Its ZIP is byte-identical to the ZIP mounted during installation.

WinUAE 4.10.1 ran the stock installer from the rebuilt ZIP on a fresh disposable AmigaOS 3.2.2.1 hardfile. The guest rebooted into Workbench and WinUAE closed before inspection. The comparison matched the `OS3.2` volume label and all 8,689 entries with zero added, removed or changed paths relative to stock. It traced 3,813 added or changed paths relative to vanilla. The comparison includes paths, file bytes, protection masks and comments. Modification times are excluded under the existing parity rule. Coverage now spans 23 catalogue entries, 1,691 files and 205 drawers, with zero shared claims. [Installer completion](install-complete.png) [Rebooted Workbench](rebooted-workbench.png) [Source ledger](final-build/BestClassicWB.sources.json) [Parity report](installed-parity.json) [Coverage](../../package-coverage.json)

## Runtime

The rebuilt smoke copy and stock control use the same A1200, 68020, no-FPU configuration with guest networking disabled. The guest script reads the installed versions and runs read-only probes for the current graphics.library `Text()` vector and the two public message ports. A return code of 0 indicates a signature or port match. A return code of 5 indicates absence.

- The rebuilt Workbench rendered its title, icon labels, and shell output. The `Text()` vector targeted the 12-byte entry signature of the verified FText patch. FPPrefs registered `FPPrefs Port`. The FullPalette editor opened through `WBLoad` with the installed palette. Pen 0 displayed RGB 170/170/170 and Locked, matching the palette file.
- TitleShadowPrefs opened through `WBLoad` and showed the stock Workbench entry with Normal active shadow, None inactive shadow, custom pens enabled and Birdie mode clear. On the unchanged rebuilt installation `TSPORT` was absent. A direct invocation of `C:TitleShadow` reported that the file is not executable and returned 10. The disposable stock control reproduced the missing port and identical shell result. It also passed the FText signature and FPPrefs port checks. [Stock version and probe output](stock-smoke-runtime.png) [Stock smoke parity](stock-smoke-parity.json)
- A diagnostic run on the rebuilt smoke copy enabled execute permission on `C:TitleShadow`, started it, found `TSPORT`, and reopened TitleShadowPrefs. Comparing the same active title-bar region before and after showed 308 blue background pixels turn black beneath the white title text. The only compared disk difference from stock on this diagnostic copy is protection 2 to 0 on `C/TitleShadow`. The verified installed hardfile retains the stock mask.

[Guest script](media/Smoke) [Probe generator](make-probes.py) [Rebuilt version and probe output](smoke-runtime.png) [Palette editor](smoke-fullpalette.png) [TitleShadow settings](smoke-titleshadow-prefs.png) [Enabled diagnostic](smoke-titleshadow-enabled.png) [Diagnostic disk comparison](smoke-diagnostic-diff.json)

[Run inputs](run-inputs.json)

## Reproduce from the repository root

Use a new output name for each build, the repository's populated archive cache, and the Amiga LZX CLI on PATH.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/workbench-display'
$archives = 'tmp/baseline/distribution-archives'
foreach ($package in @('ftext', 'fullpalette', 'titleshadow')) {
    & $python tools/package.py build $package --archives $archives --output "$batch/$package-recheck.hdf"
    & $python tools/package.py verify $package --hardfile "$batch/$package-recheck.hdf"
    & $python tools/package.py verify $package --hardfile tmp/baseline/BCWB-v2.1.12-installed.hdf
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $archives --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Boot a fresh vanilla copy using the install profile. Mount the rebuilt ZIP as `Reference:BCWB.zip`, run `Execute Reference:Install`, confirm the stock installer, and reboot after completion. Close WinUAE after Workbench opens. Boot separate disposable images with the smoke and stock smoke profiles. Use `Execute Reference:Smoke`, `Execute Reference:Palette` and `Execute Reference:Shadow` for the baseline checks. Use `Execute Reference:ShadowEnabled` only on the disposable rebuilt diagnostic copy. [Install profile](install.uae) [Smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Install script](media/Install)

```powershell
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/distribution.py verify-install --clean $clean --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/final-build/BestClassicWB.sources.json" --report "$batch/rebuilt/installed-parity.json"
foreach ($package in @('ftext', 'fullpalette', 'titleshadow')) {
    & $python tools/package.py verify $package --hardfile "$batch/rebuilt/installed.hdf"
}
& $python tmp/baseline/update_package_coverage.py
```
