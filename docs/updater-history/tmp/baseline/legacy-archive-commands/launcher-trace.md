# Batch 33 installed routes and ownership

The general BCWB_Files copy installs three commands and two English manuals. The installer's explicit execute-permission changes omit these commands. Each batch-owned file has mask 2 and an empty comment. The shared C, Locale, Locale/Help and Locale/Help/english drawers have mask 0 and empty comments. [Stock metadata and reverse ownership](archive-comparison.json) [Installer](../../../src/BestClassicWB/BCWB)

| Entry point | Shipped configuration |
| --- | --- |
| Directory Opus ARC | The class record is ARC and includes an $1A08 header match and #?.arc. The action record matches *.arc. Extract and double-click call `ARC x {f}`. Test calls `ARC t {f}`. List calls `ARC v {f}`. |
| Directory Opus ARJ | The class record is ARJARC with #?.arj. Extract and double-click call `UnARJ x {f}`. Test calls `UnARJ t {f}`. List calls `UnARJ l {f}`. |
| Directory Opus ZOO | The class record is ZOO and includes a ZOO signature and #?.zoo. The action record matches *.zoo. Extract and double-click call `ZOO x// {f}`. Test calls `ZOO -test {f}`. List calls `ZOO v {f}`. |
| Directory Opus helper | These actions use the shared `SYS:Programs/DOpus/c/DOpusRT` helper. Directory Opus owns both configuration files and the helper. |
| Workbench defaults | Workbench uses the shared `ENVARC:deficons.prefs` and default icons in `ENVARC:Sys`. No dedicated `def_arc.info`, `def_arj.info` or `def_zoo.info` is installed. The generic `def_archive.info` has no default tool. |
| Workbench unarchiver | ToolsMenu and WBDock target `SYS:Programs/Voodoo-X/Voodoo-X`. Voodoo-X uses the stock xadmaster library's internal Arc, Arj and Zoo clients. They have their own package entries. Installed xfd depackers retain their existing ownership. |
| Processfile ARexx | Its archive dispatch table lists only LHA, LZH and LZX. ARC, ARJ and ZOO have no entry. |
| Documentation | `SYS:Locale/Help/english/arc.doc` and `unarj.doc` are plain text files with no companion icons. Zoo has no installed manual. |

[Directory Opus actions](../../../src/BestClassicWB/BCWB_Files/Programs/DOpus/s/DirectoryOpus.CFG) [Directory Opus classes](../../../src/BestClassicWB/BCWB_Files/Programs/DOpus/s/DirectoryOpus.CLA) [WorkBench Processfile](../../../src/BestClassicWB/BCWB_Files/Rexxc/Processfile.rexx) [Stock XAD client list](../archiving/rebuilt/stock-smoke-guest-output/xad-clients.txt)
