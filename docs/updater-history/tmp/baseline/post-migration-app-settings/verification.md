# Application startup, shortcuts and help verification

The runtime trials used disposable copies of a fresh development install in WinUAE 4.10.1 with the saved A1200 AGA profile, Kickstart 47.111 and a 68020/68882. AmigaOS 3.2.2.1 booted with fixture media read-only and socket emulation disabled.

## EaglePlayer

The installed Workbench icon opened EaglePlayer 2.06 without the startup configuration warning. ARexx reported that the player started idle, then loaded the local ProTracker fixture and reported playback with the expected module filename. [Startup window](runtime/eagle/eagle-startup.png) [Playback window](runtime/eagle/eagle-playing.png) [Playback log](runtime/eagle/result/eagle.log) [Original stock warning](../audio-players/rebuilt/eagleplayer-stock-warning.png)

## ToolAlias and ToolsMenu

Both commodities were active. Control+Alt+T opened ToolsMenu, and Control+Alt+A opened ToolAlias. ToolAlias reads its key from the shipped Workbench icon. [ToolsMenu key](runtime/toolalias/tools-menu-hotkey.png) [ToolAlias key](runtime/toolalias/tool-alias-hotkey.png) [Commodity tasks](runtime/toolalias/commodity-startup-tasks.txt) [Original stock behavior](../workbench-startup/rebuilt/stock-smoke-hotkey.png)

## SimpleFind

The installed Workbench icon started SimpleFind with the shared `SYS:Prefs/SimpleFind.prefs`. SnoopDos recorded successful access to the profile, the configured dog image and the English guide. The Help key opened the guide from the app. **Settings > Edit Prefs**, invoked with Right Amiga+P, opened the installed preferences editor. The guide and image bytes match the existing pinned SimpleFind archive. [Application and logo](runtime/simplefind-verified/simplefind-launch.png) [Integrated help](runtime/simplefind-verified/simplefind-help.png) [Preferences editor](runtime/simplefind-verified/prefs-probe-open.png) [SnoopDos trace](runtime/simplefind-verified/result/consumer.log) [Original stock check](../search-and-editors/rebuilt/verification.md#workbench-smoke-checks)

## TransADF

The original `Aminet readme file` link opened the installed `TransADF.readme` in MultiView. The installed readme matches the version 4.0.46 archive member. [Guide index](runtime/transadf/transadf-guide.png) [Readme opened from the link](runtime/transadf/transadf-readme.png) [Original stock failure](../disk-images/rebuilt/stock-transadf-readme-link.png)

## Fresh development installation

The local development ZIP installed into a verified vanilla hardfile, then booted from that hardfile alone. The closed inventory matched all 8,692 expected paths, kinds, contents, protection masks and comments. Three new archive members and three configured file replacements accounted for the full ZIP and hardfile delta. The build accepted the three declared additions and the strict stock-layout comparison rejected the expanded layout. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime checks](install-verification.json) [Local commits](commits.json)
