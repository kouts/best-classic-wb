# Batch 38 ownership and caller trace

The three manifests own five literal files. All five have protection mask 2 and empty Amiga comments. The shared `Libs`, `L`, `Locale`, `Locale/Help`, `Locale/Help/english`, `Tools` and `Tools/Commodities` drawers have mask 0 and empty comments. The stock installer places these entries with its regular payload copy. [Stock metadata and archive hashes](archive-comparison.json)

| Entry | Installed ownership | Source |
| --- | --- | --- |
| parm 13.6, 30 March 1995 | `Libs/parm.library` | Exact `WBRun/parm.library` member from the pinned WBRun fix. BetterWB3 also contains identical bytes. |
| screennotify 1.2, 18 January 2005 | `Libs/screennotify.library` | Exact 1,852-byte 68k member of AIAB r10.7 beta 9. Aminet's `ScreenNotify10.lha` contains a 2,608-byte 1.0 library and the public API documentation. The standalone release or source of 1.2 remains unresolved. |
| PM 37.8, 21 April 1992 | `Tools/Commodities/PM`, `Tools/Commodities/PM.info`, `Locale/Help/english/PM.doc` | The historical FUNET archive supplies `PM/pm` and `PM/PM.doc`. BetterWB2 and BetterWB4 independently match the executable and help. The publisher and BetterWB icons differ. The BCWB icon is pinned by SHA-256. Its earlier source remains unresolved. |

## Workbench launch

`C:WBRun` 2.2 opens `parm.library` v9 or later. The WBRun disassembly shows the library open with minimum version 9, argument population through the ParM vector at −66, launch through −54, and a wait on an Exec message port for `SYNC`. The published WBRun document describes the detached launch and completion wait. [Stock WBRun disassembly](source/WBRun-disassembly.txt) The installed command and its English document retain the WBRun manifest. The stock mask denies direct Shell execution. The RAM test uses a byte-identical copy with the execute bit enabled and the installed ParM library. The shipped MultiView consumes the Workbench argument and displays the guide marker. [WBRun caller and ABI tests](rebuilt/verification.md)

The vanilla HDF supplies `C/WBLoad` 47.1 and `Libs/workbench.library` 47.37. Their hashes are identical on the stock-installed disk. The Workbench 3.2.2.1 route can open the installed PM icon and tool even though the direct Shell route fails. iGame 2.4.6 references both commands and falls back to WBRun when WBLoad is absent. The vanilla HDF and installed binaries were scanned for both library names. The Workbench library and WBLoad have no matching ParM or ScreenNotify name reference. The distinct WBStartEmu manifest owns `Libs/wbstart.library` and `L/wbstart-handler`. [Vanilla and stock caller scan](caller-scan.json)

## Screen notifications and active clients

The stock startup sequence ends in `LoadWB`. Workbench starts `WBStartup/WBDock`, `WBStartup/NewMeter` and `WBStartup/Copper-Demon` from their respective icons. The binary scan identifies direct `screennotify.library` references in all three. Copper-Demon's guide recommends it for handling screen changes. The paired test cycles the real Workbench screen through Intuition, observes both callback messages, shows the stock dock after Workbench reopens, and opens the shipped Copper-Demon interface with its Shift+Alt+C hotkey. The separate named-screen probe verifies publish, privatize, and close messages associated with the same screen object.

The WBDock binary under `Expansion/WBDock2` matches the active copy by SHA-256. `Expansion/NewMeter/NewMeter` matches the active NewMeter. `Expansion/Copper-Demon/Enable/WBStartup/Copper` matches the active Copper-Demon executable despite the different name. The TinyMeter optional payload is a distinct executable. All these copies keep their existing package assignments or queued ownership. The stock HDF contains a single `screennotify.library` file. The `L:` drawer has no ScreenNotify handler. The configured A1200 ROM has no literal ParM or ScreenNotify library name. [ROM scan](rom-scan.log) [Caller and duplicate hashes](caller-scan.json)

MUI's two libraries, Directory Opus, EaglePlayer and ACDPlay also embed the name. The scan establishes references. Runtime coverage is confined to the described startup and fixture routes.

## PM

The PM tool icon in `SYS:Tools/Commodities` launches the CPU Usage Monitor in Workbench context. PM's English document describes its Exec scheduling hooks and the EClock timer. The monitor samples whole-system or individual-task load and has a distinct interactive chart. The shipped context tested here is the default global monitor. PM ships in the Commodities drawer as a manually launched tool. The PM executable carries no ParM or ScreenNotify library name reference and has its own package entry. [PM caller test](rebuilt/verification.md)
