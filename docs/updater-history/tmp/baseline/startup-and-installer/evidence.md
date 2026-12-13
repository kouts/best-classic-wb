# Batch 56 startup and installer ownership

Batch 56 reconciles the 15 files, one drawer and eight literal removals reserved at Batch 55. The publication ZIP source ledger changes only the five checked BCWB input records below. No installed bytes, ZIP paths, entry attributes, ZIP timestamps, or installer commands changed. The original installer is the released script with SHA-256 `2a907de47c36493c2018c80458722a5e73ae7fb30021be09a3e1c25d44b60426`. [Batch 55 reservation](../workbench-settings/stock-ownership.json) [Stock installer](../../../src/BestClassicWB/BCWB) [Source comparison](rebuilt/ledger-diff.json) [Metadata and versions](stock-ownership.json)

## Checked BCWB sources

| Installed path | Stock identity and source |
| --- | --- |
| `S/Startup-sequence` | 2,677-byte patched hard-drive startup script carrying the 47.19 header. The BCWB input adds its graphics patches, shared startup and icon configuration, and Workbench launch sequence. |
| `S/User-Startup` | 540-byte BCWB script that sets up MUI and Miami assigns. Its clean predecessor is 659 bytes. |
| `S.info` | 2,104-byte BCWB drawer icon. |
| `Tools/Commodities/MenuTools.info` | 1,601-byte BCWB icon over the 509-byte clean icon that the script copies from WBStartup. |
| `WBStartup/ClickToFront.info` | 1,693-byte BCWB icon over the 599-byte clean icon that the script copies from Tools/Commodities. |
| `S` | Shared drawer with protection mask 0 and an empty comment before and after installation. The overlay includes an S drawer entry. The inventory change is its modification time. |

All five installed files have mask 2 and an empty comment. The pinned BestWB, BetterWB, ClassicWB FULL and OS39, MagicWB 1.2 and 2.1p, and AmigaSYS sources and the local BestWB and icon collections yielded no exact candidate. The two customized scripts and the three independent icon origins remain unresolved beyond the SHA-256-checked BCWB checkout. The published asset pair has its own checked release sources beside the installer. [Catalogue](../../../packages/bcwb-startup.json) [Compared archives and members](archive-comparison.json)

## Installer actions and literal paths

| Stock action | Result |
| --- | --- |
| Relabel the volume returned by `WHICH SYS:` | `OS3.2`. The routine clean disk already has this label. |
| Rename `S/Startup-Sequence` | `S/Startup-Sequence.bak` is the original 2,000-byte 47.19 script with mask 52290. The overlay installs the differently cased `S/Startup-sequence`. The literal clean spelling is one of the eight removals. |
| Rename `S/User-Startup` via the script spelling `S/user-startup` | `S/user-startup.bak` is the clean 659-byte stream with mask 52290. The overlay restores the same literal `S/User-Startup` path with replacement bytes. |
| Rename `Libs/icon.library` | `Libs/icon.library.bak` is OS 47.5 with mask 34823. The catalogue overlays the TC020 PeterK build at the original path. |
| Rename the native ILBM and JPEG classes into `Storage/DataTypes` | Native ILBM 47.6 dated 5.9.2021 and JPEG 47.8 retain their clean bytes and mask 52226. The catalogue overlays its newer ILBM 47.6 dated 22.12.2021 at the original class path. The clean JPEG class path is removed. No class icon moves occur on this source disk. |
| `DELETE FORCE` the native JPEG descriptor and icon | `Devs/DataTypes/JPEG` (47.6) and `Devs/DataTypes/JPEG.info` are absent. |
| Copy then delete MenuTools and its icon from `WBStartup` | The ARexx script 47.1 at `Tools/Commodities/MenuTools` keeps the clean bytes and mask 60928. The BCWB overlay replaces the interim icon at the destination. Both original literal paths are removed. |
| Copy then delete ClickToFront and its icon from `Tools/Commodities` | The commodity 47.6 at `WBStartup/ClickToFront` keeps the clean bytes and mask 60928. The BCWB overlay replaces the interim icon at the destination. Both original literal paths are removed. |
| `COPY CLONE` from `System/Installer` | Both the original and `C/Installer` have the same 47.19 bytes, mask 60928 and empty comment. |
| `PROTECT +e` | FBlit 3.79, FText 1.7 and FPPrefs 40.22 each have final mask 0. The existing package entries own the respectively pinned FBlit, FText and FullPalette archive inputs. |
| Copy the installer readme and icon | `Locale/Help/BCWB.readme.txt` and `Locale/Help/BCWB.readme.txt.info` have mask 2 and exactly match the two top-level release assets. |

The eight persistent clean-derived files preserve their exact lengths, hashes, masks and comments. Moves to temporary icon destinations, replacements at the same literal path, and protection changes are operation records. They add no second final owner. [Operation records and removed paths](rebuilt/installed-parity.json)

## Coverage

The stock inventory has 3,460 added or changed files, 373 drawers, and eight removals, for 3,841 literal path effects. The 121 catalogue entries own 3,450 of the files and all 373 drawers. The installer accounts for the remaining ten files and eight removals. The parity comparison excludes 20 timestamp-only drawer changes, including `S`, and therefore reconciles 3,821 material effects. Both counts have zero unexplained paths and zero ownership overlaps. Relabeling is a volume operation outside both path totals. The three protection operations are included in the final metadata of their package-owned files. [Coverage](../package-coverage.json) [Parity](rebuilt/installed-parity.json)
