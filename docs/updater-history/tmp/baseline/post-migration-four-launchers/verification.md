# Four post-migration launcher batches

The earlier paired stock runs reproduced all seven Shell execution denials. This round sets the corresponding execute permissions in the normal ZIP installer and package catalogue. The WinUAE 4.10.1 tests used an A1200 AGA 68020/68882 profile and one disposable copy of the fresh installation for each batch.

## Editors

JanoEditor opened its RAM text fixture from the installed Shell path. Amiga+W saved the exact expected edited text. Starting JanoEditor from its program drawer let Amiga+T open JanoPrefs with the saved tab width of eight. Starting the same executable from a different drawer saved the text but reported JanoPrefs as an unknown command for Amiga+T. The bundled guide documents the search order, and that launcher issue remains open. [Other-drawer control](runtime/editors/jano-prefs.png) The installed SimpleFind Preferences editor opened from Shell. [Jano edit](runtime/editors-drawer/jano-saved.png) [Edited bytes](runtime/editors-drawer/result/edited.txt) [JanoPrefs](runtime/editors-drawer/jano-prefs.png) [SimpleFind Preferences](runtime/editors-drawer/simplefind-prefs.png) [Stock evidence](../search-and-editors/rebuilt/verification.md#workbench-smoke-checks)

## Archive helpers

The installed exe2arc command produced identical valid ZIPs through autodetection and explicit ZIP selection. Each ZIP held the exact 1,696-byte fixture. The plain-input control returned 20 and produced no ZIP. HackProPack reported the known match for the retained keyed RNC fixture and reported no match for the separate control. Both outcomes returned 0, as in the earlier stock diagnostic. The plain-input control returned 10. The fixture decoder recovered the original marker byte for byte. [Guest log](runtime/archives/result/native.log) [Original archive fixtures](../archive-and-compression-helpers/rebuilt/verification.md#separate-ram-diagnostics)

## Gui4Cli

The installed Gui launcher started the installed Gui4Cli interpreter for the Shell and Workbench project routes with a temporary GUIs: assign in RAM. The button and close actions produced the exact markers for both launches. The interpreter accepted ARexx QUIT and removed its port after each run. [Shell window](runtime/gui/shell-gui.png) [Workbench project window](runtime/gui/workbench-gui.png) [Shell port checks](runtime/gui/result/shell-gui-ports.log) [Workbench port checks](runtime/gui/result/workbench-gui-ports.log)

## AmigaKeyRemapper

The installed command ran in the background. Left Amiga+E opened Workbench Execute with the remapper active and wrote the expected marker. Break returned 0, the task disappeared and Right Amiga+E opened Execute again and wrote the restoration marker. The opposite-qualifier controls showed the Workbench desktop without the requester. [Active shortcut](runtime/remap/active-left-e.png) [Restored shortcut](runtime/remap/stopped-right-e.png) [Run and Break results](runtime/remap/result/results.log) [Original paired diagnostic](../input-and-screen-utilities/rebuilt/verification.md#separate-amigakeyremapper-ram-diagnostic)

## Fresh development installation

The local development ZIP installed on a fresh AmigaOS 3.2.2.1 hardfile and booted into Workbench with the installer media detached. The closed OS3.2 inventory matched all 8,689 expected paths, contents, protection masks and comments. The seven execute bits account for the full inventory delta. The disposable runtime comparisons are recorded in the combined report. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime comparison](install-verification.json) [Local commits](commits.json)
