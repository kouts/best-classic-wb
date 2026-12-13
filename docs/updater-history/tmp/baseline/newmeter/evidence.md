# Batch 52 NewMeter and TinyMeter ownership

The stock path set comprises 204 files in Expansion/NewMeter, the adjacent Expansion/NewMeter.info, the two WBStartup/NewMeter files and 14 drawers inside the expansion tree including its root. All 207 files have protection mask 2 and all 14 drawers have mask 0. Their Amiga comments are empty. The manifest preserves the literal on-disk French and Turkish catalogue paths and keeps Expansion and WBStartup shared. [Manifest](../../../packages/newmeter.json) [Batch 41 stock path and metadata comparison](../research-newmeter/archive-comparison.json)

| Source | Files | Evidence |
| --- | ---: | --- |
| Thomas Rapp's NewMeter 1.439 publisher capture of 28 August 2024 | 10 | The five compiled catalogs and five translation sources match stock by SHA-256. A fresh download matched the Batch 41 archive SHA-256 58cfd026e0b4f3af748a116236e92c3b9c4ca3661807a4dd34d389337b46fb6f. Only those ten members are used. |
| Tinic Urou's 1996 TinyMeter V4.31 release on Aminet | 188 | The main executable, three Patterns and 184 Pictograms match stock by SHA-256. FAU and Aminet supply the same 383,609-byte archive with SHA-256 e5f4d12ab8f159dc4d1f586a83858eb0448acf4ef95ae4b6d4ca55bba1431a3d. The same-named members are used for Clone.small and CopyAs.small, which share bytes. |
| Checked BCWB 2.1.12 inputs | 9 | Both NewMeter executables, five distinct icons, the Tooltypes document and the TinyMeter preferences stream match the stock HDF and release ZIP by SHA-256. |

The raw publisher archive names for the French and Turkish catalogs use Latin-1. The package builder decodes 7-Zip's Windows OEM output for source lookup and uses the literal stock bytes for the installed names. [Exact source member comparison](research/exact-source-matches.json) [Publisher capture](https://web.archive.org/web/20240828114846id_/https://thomas-rapp.hier-im-netz.de/downloads/newmeter.lha) [Aminet download](https://aminet.net/util/wb/Tinymeter_V431.lha) [FAU mirror](https://ftp.fau.de/aminet/util/wb/Tinymeter_V431.lha)

Both 45,832-byte NewMeter executables identify as 1.431 (22 November 2023) and have SHA-256 0f96ad7452ce68dfaa41446bcfa430fb1ee5aa9be0613e8daf0531f8d72c2a42. The archived 1.439 executable differs. The original 1.431 download and an independent exact executable remain open. Batch 41 identified the April 2024 A1K bundle report and a dated late-2023 or early-2024 backup of the publisher download as leads. The differing serialized NewMeter icons and Tooltypes document also have no proven exact external source. [Batch 41 research](../research-newmeter/evidence.md)

## Workbench activation and settings

- Stock Workbench launches WBStartup/NewMeter with its own WBTOOL icon and 4096-byte stack. It has DONOTWAIT, DELAY=3, XPOS=-9, YPOS=8, FONT=helvetica/11, NOVOL=#?, UPDATE=3, IDLETASK and an empty WIFIDEVICE. The icon keeps the optional and disabled tooltypes verbatim. The byte-identical copy in Expansion/NewMeter has a distinct tool icon with DELAY=1, XPOS=-8, YPOS=24, NOVOL=RAM, disabled IDLETASK and WIFIDEVICE=Devs:Networks/prism2.device.
- The expansion drawer icon and the Tooltypes project icon are distinct BCWB files. The project calls Multiview. The three patterns and 184 pictograms were moved from the earlier BCWB TinyMeter drawer when NewMeter replaced it.
- The dormant Enable tree holds TinyMeter V4.31, its separate 8192-byte-stack icon with DONOTWAIT and STARTPRI=-100, and its 2,540-byte TM40 preferences file. The preferences name the Workbench public screen, XHelvetica.font and SYS:Expansion/Patterns/Leather. The shipped Leather file lives at SYS:Expansion/NewMeter/Patterns/Leather. The stock startup exposes ENVARC: through RAM:ENV and assigns ENV: there and stock leaves the TinyMeter pair and preferences inside Enable.
- The author guide documents the WBStartup pair. An older local BCWB TinyMeter_enable script copies its Enable subtree into SYS: from the historical TMeter drawer. Batch 52 uses only the equivalent three file copies from the shipped Enable drawer on disposable copies, with the normal NewMeter pair moved aside there to make TinyMeter observable.

[Parsed icon fields](research/icon-fields.log) [BCWB move](https://github.com/kouts/best-classic-wb/commit/89b2def) [Device setting change](https://github.com/kouts/best-classic-wb/commit/d19bbf2) [IDLETASK change](https://github.com/kouts/best-classic-wb/commit/09d3475)

