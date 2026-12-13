# Batch 17 font verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The three manifests map ten stock files and three drawers. Eight files match pinned archive members and two retain checked BCWB inputs. All files have protection mask 2, all three drawers have mask 0, and all comments are empty. The stock installer copies the fonts as part of the system payload. The catalogue now covers 2,155 installed files and 260 drawers across 47 entries, with zero ownership overlaps. [Installed inventory](../../installed-additions.json) [Catalogue coverage](../../package-coverage.json)

## Font files and archive evidence

| Font | Installed descriptor entries in order | Source |
| --- | --- | --- |
| topaz6 | `Fonts/topaz6.font` maps `topaz6/8e`, the 6-pixel-wide, 8-pixel-high extended strike. | The descriptor and bitmap match the shared ViNCEd 3.107 archive by SHA-256. |
| XCourier | `Fonts/XCourier.font` maps `XCourier/11`, `XCourier/13`, and `XCourier/15`. | All three bitmaps match Martin Huttenloher's MagicWB 2.1p archive. The checked BCWB descriptor keeps the installed record order. |
| XEN | `Fonts/XEN.font` maps `XEN/11`, `XEN/8`, and `XEN/9`. | All three bitmaps match the same MagicWB 2.1p archive. The checked BCWB descriptor keeps the installed record order. |

The MagicWB 2.1p XCourier descriptor orders the strikes 13, 15, 11. Its XEN descriptor orders them 9, 8, 11. Each installed descriptor is a permutation of the upstream 260-byte records, with every raw record matching byte for byte. The exact upstream byte streams for both installed descriptors remain unresolved. Kotler's AROS bundle repeats all three XCourier bitmap hashes and uses a third descriptor order. SysSpeed 2.6 repeats all three XEN bitmap hashes and adds a 13-pixel member and descriptor record. That member is absent from the installed family. The ISO-8859-2 variants differ for all eight compared paths. The examined MagicWB 2.0e, MagicWB 1.3, and StandardMagicWB downloads contain no XCourier or XEN descriptors or strike drawers. The shared 2.1p archive also matches the queued XHelvetica strikes at 9 and 13 pixels. Its XHelvetica descriptor and 11-pixel bitmap differ. [SHA-256 and raw descriptor comparisons](../archive-comparison.json) [ViNCEd 3.107](https://web.archive.org/web/20240509064829id_/http://sg.aminet.net/util/shell/ViNCEd.lha) [MagicWB 2.1p](https://se.aminet.net/util/wb/MagicWB21p.lha)

## Shipped preferences and ownership

- The installed ViNCEd guide describes topaz6 as an optional console font. The shipped `Prefs/Env-Archive/ViNCEd.prefs` leaves `DEFAULT_FONT` blank. No shipped active XCourier selection was identified.
- The shipped `Prefs/Env-Archive/Sys/Font.prefs` selects `XEN.font` at 11 pixels as System Default Text. The Workbench Icon Text and Screen Text records select Helvetica at 13 pixels. The shared system preferences retain ownership of that file.
- The shipped Directory Opus configuration references XEN at 8 and 11 pixels. DeliTracker's saved configuration and Workbench icon tooltypes reference `xen.font`. EaglePlayer's BifatGUI and Eagleplayer1x-GUI binaries contain `XEN.font` references. The MiamiDx guide gives XEN/9 as an example Telnet profile setting.
- The MUI XEN and Stuntzi presets reference XEN/9. The dirkf preset references XEN/8 and XEN/9. The existing MUI entry owns all 84 theme images and eight drawers under `Expansion/MUI/Images/XEN` as well as `Expansion/MUI/Presets/XEN.prefs`. Its mappings and the application preferences are preserved. [MUI ownership](../archive-comparison.json)

## Rebuild and fresh installation

The shared archive cache verified all pins. All three manifests verified on their transport hardfiles, the stock reference and the rebooted install. The distribution build checked all 3,459 published files and sourced 2,155 through the catalogue. The new profiles reuse the A1200 setup with a SHA-256-identical copy of the vanilla hardfile. The install profile mounted the exact final ZIP and guest helpers on read-only Reference:. The ZIP SHA-256 is `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. [Archive checks](archive-check.log) [Package checks](package-check.log) [Build log](build.log) [Mounted source ledger](media/BCWB.sources.json)

The guest ran the stock installer through the existing `Reference:Install` wrapper and rebooted to Workbench. After WinUAE closed, all 8,689 entries matched stock by path spelling, type, file bytes, protection and comment, and the volume label matched. The parity report traced 3,813 changed or added paths with zero unattributed paths. The comparison excludes modification times. The expected missing TZ warning from the reused UnZip helper also appeared on the Batch 15 published-ZIP control. [Vanilla copy hash](vanilla-copy-sha256.txt) [Installer prompt](install-prompt-live.png) [Installation complete](install-status.png) [Rebooted Workbench](rebooted-workbench.png) [Full parity report](installed-parity.json) [Published-ZIP control](../../image-datatypes/rebuilt/stock-control-prompt.png)

The repeat build produced the same ZIP and source ledger by SHA-256. The published ZIP and both guest helpers also match the inputs of the Batch 15 stock installer control. [Repeat build](final-check/build.log) [Run hashes](run-inputs.json)

## Font system smoke checks

Separate disposable rebuilt and stock hardfiles booted with the same A1200 68020 profile and guest media. On each guest the probes called diskfont.library OpenDiskFont with the named family, exact size and style. Each call returned a disk-loaded, designed font with the requested height and style and the expected nominal width, baseline and row stride. Each probe compared every byte of the returned glyph bitmap with the corresponding installed HUNK bitmap. Both guests returned 0 for all seven probes and wrote byte-identical logs. [Probe generator](make-font-probes.py) [Guest commands](smoke-media/FontBody) [Rebuilt log](rebuilt-guest-output/fonts.log) [Stock log](stock-guest-output/fonts.log)

| Family | Actual heights and style | Bitmap bytes compared |
| --- | --- | --- |
| topaz6 | 8 pixels, extended | 1,136 |
| XCourier | 11, 13, and 15 pixels, regular | 2,112, 2,912, and 2,910 |
| XEN | 8, 9, and 11 pixels, regular | 1,360, 1,206, and 2,486 |

The Font Preferences editor showed XEN 11 as System Default Text and Helvetica 13 for Workbench Icon Text and Screen Text on both guests. The configured third-party applications and MUI presets were inspected on disk. The runtime test covered Amiga font loading and Font Preferences. Neither smoke hardfile changed by SHA-256. [Rebuilt editor](rebuilt-font-prefs.png) [Stock editor](stock-font-prefs.png) [Run hashes](run-inputs.json)

The existing blank cold-start symptom appeared on both smoke copies. A WinUAE soft reset brought each to Workbench. The font probes then passed on both guests. [Rebuilt cold capture](rebuilt-smoke-cold.png) [Stock cold capture](stock-smoke-cold.png) [Issue log](../../../docs/post-migration-issues.md#winuae-and-installer-transport)
