# Batch 55 Workbench source and ownership evidence

The closed AmigaOS 3.2.2.1 and BCWB 2.1.12 hardfiles match the registered references. The post-Batch 54 coverage yields 184 files and 25 drawers for this batch, with file protection mask 2, drawer mask 0 and empty comments throughout. The ownership audit records the exact installed names, hashes, metadata, relevant version strings, icon companions, and archive matches. It also records the 15 files, S drawer and eight removals reserved for Batch 56. Those include S.info, the startup streams and backups, the Installer copy, the two datatype moves, the MenuTools and ClickToFront moves and icons, and the installer readme pair. [Ownership audit](stock-ownership.json) [Starting coverage](package-coverage-before.json) [Stock installer](../../../src/BestClassicWB/BCWB)

| Owner | Files | Drawers | Scope |
| --- | ---: | ---: | --- |
| bcwb-workbench-settings | 22 | 7 | Seven saved preference streams and their project icons, TextEdit preferences, legacy UNP.prefs, two images and settings-drawer icons |
| bcwb-workbench-icons | 152 | 12 | Volume, drawer, application and default icons and shared drawer metadata |
| bcwb-local-help | 4 | 3 | English Boards, Installer and MMU guides and the Native readme, plus shared Locale and Help drawers |
| processfile | 1 | 1 | ProcessFile.rexx 0.23 and shared Rexxc drawer metadata |
| directory-opus | 2 | 0 | ClearRAM script and companion icon used by the shipped button bank |
| igame | 2 | 0 | IGAME.1.cfg and IGAME.1.prefs under ENVARC:mui |
| lha | 1 | 0 | ENVARC:LHAOPTS, the four bytes `-b32` |
| xadmaster | 0 | 1 | English xad help drawer shared with exe2arc |
| xfdmaster | 0 | 1 | English xfd help drawer shared with HackProPack |

The shared flag allows AmigaOS, other catalogue owners and the stock installer to populate co-resident paths. The private TextEdit settings drawer and pattern drawer contain only paths from their owner. Of the 164 serialized icons, 46 accompany unchanged AmigaOS file streams. The literal stock spellings def_RAM.info, def_cd0.info and def_pdf.info map to the checkout spellings def_ram.info, def_CD0.info and def_PDF.info. The overlay preserves the entire icon stream, including artwork, position, Default Tool and ToolTypes. AmigaOS supplies Font 47.11, WBPattern 47.17, Workbench 47.32, TextEdit 47.66, CMD 45.8 and the other unchanged editor and tool payloads. [Per-path icon and OS evidence](stock-ownership.json)

## Exact members and comparisons

| Installed path | Exact verified member |
| --- | --- |
| Locale/Help/english/Boards.guide | BestWB 1.3 → BestWB6.adf → 6.zip → Locale/Help/english/Boards.guide, documents Boards.library V 3.42 |
| Locale/Help/english/Installer.guide | Installer-43_3.lha → Installer43_3/Installer.guide, ESCOM 1.19, also exact in BetterWB4.zip |
| Locale/Help/english/MMU.guide | BestWB 1.3 → BestWB3.adf → 3.zip → Locale/Help/english/MMU.guide, 1.21 |
| Prefs/Env-Archive/LHAOPTS | BetterWB5.zip → Prefs/Env-Archive/LHAOPTS, corroborated by the publisher BetterWB media and BestWB 1.3 |
| Prefs/Patterns/Copper_32C+.iff | ClassicWB OS39 v28 via HstWB conversion → Prefs/Presets/Copper/Copper16x16.iff |
| Rexxc/Processfile.rexx | DefIcons44.lha → DefIcons44/s/Processfile.rexx, 0.23 (03.01.00), including serialized line endings |
| System/ClearRAM | ClassicWB OS39 v28 via HstWB conversion → System/ClearRAM |

The pinned containers and each selected member were verified by SHA-256. The remaining 177 shipped streams use checked BCWB inputs. BetterWB's older Boards guide, ClassicWB's later Amiga Inc. Installer guide with the same version number, and the current MMULib 1.30 guide all differ. The local original Native.lha contains the exact Native.readme 40.5. Current Aminet and its April 2025 archive capture carry 40.6 and differ. The 40.5 public container remains open. UNPacker 2.1's UNP.prefs differs from the saved stock file, which identifies as 2.0 and has no installed UNPacker command. The version 2.0 Apaja listing remains a lead. Meaningful version identifiers are kept separate from filenames and data with no embedded version. [Archive comparison](archive-comparison.json) [Local archive corroboration](local-corroboration.json) [BestWB](https://lilliput.amiga-projects.net/BestWB.htm) [Installer 43.3](https://se.aminet.net/util/misc/Installer-43_3.lha) [DefIcons44](https://se.aminet.net/util/wb/DefIcons44.lha) [Apaja UNPacker listing](https://apajalista.net/id?id=3219)

The compared DefIcons44, BetterWB, BestWB, ClassicWB, AIAB, AmigaSYS and MagicWB streams yielded no exact in-scope icons. Their separate serialized origins, Window_Background.iff and the customized saved Workbench streams remain open. The checked copies preserve the stock settings and art.

## Runtime relationships

S:Startup-sequence links RAM:ENV to ENVARC, assigns ENV:, runs IPrefs and FPPrefs, starts RexxMast, adds SYS:Rexxc to PATH, and links RAM:Disk.info to ENVARC:Sys/def_RAM.info. The native Palette.prefs is distinct from the previously catalogued fullpalette.prefs. Font.prefs contains XEN.font. The active WBPattern.prefs and Copper-Demon's optional Enable preset both refer to Copper_32C+.iff. The Copper-Demon executable, active settings and optional overlay keep their existing owner. WBDock's startup icon uses its own wbdock.config and Patterns/simple.iff. Its second item targets the existing Directory Opus executable. The DOpus button bank separately names SYS:System/ClearRAM. Processfile's TXT and GUIDE dispatch uses SYS:Utilities/MultiView and its local HTML dispatch reaches C:OpenURL. The changed default icons often name programs owned by other packages. [Startup](../../../src/BestClassicWB/BCWB_Files/S/Startup-sequence) [Display checks](../workbench-display/rebuilt/verification.md) [WBDock](../wbdock/rebuilt/verification.md) [Copper-Demon](../input-and-screen-utilities/rebuilt/verification.md) [OpenURL](../launch-helpers/rebuilt/verification.md)
