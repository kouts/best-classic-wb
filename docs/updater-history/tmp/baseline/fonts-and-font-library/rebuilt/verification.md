# Batch 18 font and font library verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The two manifests map six stock files and one drawer. Four files match pinned archive members and two use checked BCWB inputs. All six files have protection mask 2, the drawer has mask 0, and all comments are empty. The stock installer copies these additions with the shared system payload. Coverage is 2,161 files and 261 drawers across 49 entries, with zero ownership overlaps. [Installed inventory](../../installed-additions.json) [Catalogue coverage](../../package-coverage.json)

## Sources and ownership

| Installed paths | Source |
| --- | --- |
| `Fonts/XHelvetica/9` and `Fonts/XHelvetica/13` | The two strikes match Martin Huttenloher's MagicWB 2.1p members by SHA-256. |
| `Fonts/XHelvetica.font` and `Fonts/XHelvetica/11` | The checked BCWB descriptor keeps the stock record order of 9, 13, 11. MagicWB 2.1p contains the same three raw 260-byte records in the order 11, 9, 13. The two 5,104-byte 11-pixel HUNKs differ at 1,537 byte offsets, including 1,344 in the stock glyph bitmap region. |
| `Libs/ttengine.library` and `Locale/Help/english/ttengine.readme` | Both match the pinned `ttengine-68k.lha` members under `ttengine-7.2/`. The stock binary identifies as TTEngine 7.2 (22.12.2005), AmigaOS 3.0, 68020. |

The ISO-8859-2 XHelvetica descriptor and all three strikes differ. The examined MagicWB 1.3, MagicWB 2.0e, StandardMagicWB, Kotler AROS, and SysSpeed 2.6 archives have no matching XHelvetica member paths. The exact archive bytes for the stock descriptor and 11-pixel strike remain unresolved. The standalone Aminet TTEngine index readme differs from the installed English help file. The MorphOS 7.2 PPC604e library differs, and its archive contains the same English readme. The older 7.1 distribution includes a 68020 binary identifying as 7.0, a MorphOS 7.0 binary, and an AmigaOS 4.0 PPC 7.1 binary. All three libraries and its readme differ from stock. The 7.2 archive release notes record that the separate FPU build was discontinued in 6.3. [Archive and member hashes](../archive-comparison.json) [MagicWB 2.1p archive](https://se.aminet.net/util/wb/MagicWB21p.lha) [TTEngine 7.2 m68k archive](https://se.aminet.net/util/libs/ttengine-68k.lha) [TTEngine 7.2 MorphOS archive](https://se.aminet.net/util/libs/ttengine-mos.lha) [TTEngine 7.1 listing](https://aminet.net/package/util/libs/ttengine)

- The stock XHelvetica references include Directory Opus's configuration, EaglePlayer's saved configuration, MUI's Levelmeter class and three MUI presets, and the optional TinyMeter enable profile. Amiga Font Preferences select Helvetica at 13 pixels for the Workbench and screen, and XEN at 11 pixels for System Default Text. MUI, Directory Opus and EaglePlayer own their existing files. [Installed byte references](../archive-comparison.json) [Font preferences evidence from Batch 17](../../fonts/rebuilt/verification.md#font-system-smoke-checks)
- A literal byte scan of all files on the stock hardfile found the TTEngine library name only in its own binary and readme. The binary references `ENV:ttengine.database` and `ENV:ttfcodepage`. The stock path inventory contains zero TTEManager, database, codepage, example, developer, or handler files attributable to TTEngine. The two LCARS TrueType files and their Amiga outline-font descriptors belong to WBDock. Its guide names the separate `ttf.library` for its outline-font setup. [Installed byte references and companion paths](../archive-comparison.json) [Catalogue owners](../../package-coverage.json)

## Rebuild, installation, and reboot

The archive cache verified all pins, and both manifests verified on their transport hardfiles, the stock reference, and the rebooted install. The full local build checked all 3,459 published files and sourced 2,161 from the catalogue. The install profile mounted the exact rebuilt ZIP and stock-installer wrapper on read-only Reference:. Its writable hardfile began as a SHA-256-identical vanilla AmigaOS 3.2.2.1 copy. The repeat build produced identical ZIP and source ledger hashes. The mounted ZIP SHA-256 is `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. [Pinned archives](archive-check.log) [Package checks](package-check.log) [Build log](build.log) [Repeat build](repeat-build.log) [Mounted source ledger](media/BCWB.sources.json) [Vanilla copy checksums](vanilla-copy-sha256.txt)

The installer reported completion, and the guest rebooted to Workbench. After WinUAE closed, the rebuilt `OS3.2` volume matched all 8,689 stock entries by path spelling, type, bytes, protection and comment. The parity report traced 3,813 added or changed paths with zero unattributed entries. The comparison excludes modification times. The reused UnZip helper showed the existing missing-`TZ` warning, also recorded with the published ZIP in the Batch 15 stock control. [Installer prompt](install-prompt.png) [Installation complete](install-progress.png) [Rebooted Workbench](rebooted-workbench.png) [Full parity report](installed-parity.json) [Published-ZIP control](../../image-datatypes/rebuilt/stock-control-prompt.png)

## Font system smoke checks

Separate disposable rebuilt and stock hardfiles used the same A1200 profile with a 68020 and no FPU. The diskfont.library probes used OpenDiskFont for each exact installed XHelvetica size and regular style. They checked that each result was a designed disk font, verified its returned metrics, and compared every byte of the returned glyph bitmap with the corresponding stock HUNK.

| Actual height | Nominal width | Baseline | Row stride | Glyph bitmap bytes checked |
| --- | ---: | ---: | ---: | ---: |
| 9 pixels | 5 | 6 | 240 | 2,160 |
| 11 pixels | 6 | 8 | 260 | 2,860 |
| 13 pixels | 7 | 9 | 272 | 3,536 |

The controlled TTEngine probe called Exec OpenLibrary, verified live version 7 and revision 2, opened the WBDock-owned LCARSGTJ2 TrueType file directly with TT_OpenFontA at 20 pixels, and used TT_GetPixmapA to render the four characters BCWB. The probe required a valid 16-byte TT_Pixmap header, positive dimensions, and a nonzero grayscale pixel. It then freed the pixmap and closed the font and library. The checks covered direct-file rendering through the installed library. The application settings listed above were inspected on disk. [Probe source](make-probes.py) [Guest commands](smoke-media/FontBody)

Both guests returned 0 on all four checks and wrote identical logs. The checked hardfiles retained their starting SHA-256 values. An initial test program on both guests passed the text argument pointer to Exec CloseLibrary and caused the same software failure. The corrected probe passed the library base and completed on both guests. [Rebuilt guest log](rebuilt-guest-output/fonts.log) [Stock guest log](stock-guest-output/fonts.log) [Host run log](smoke-run.log) [Input and result hashes](run-inputs.json)

Both smoke copies showed the existing blank WinUAE cold-start screen. A soft reset and a longer wait brought each to Workbench. [Rebuilt cold capture](rebuilt-smoke-cold.png) [Stock cold capture](stock-smoke-cold.png) [Issue log](../../../docs/post-migration-issues.md#winuae-and-installer-transport)
