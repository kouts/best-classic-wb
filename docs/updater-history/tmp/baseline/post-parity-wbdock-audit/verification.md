# Workbench application launch audit

The audit used the closed development install at `0809d0b` and separate emulator copies. WinUAE ran an A1200 with a Blizzard 1230 IV, a 68030 MMU, 68882, 64 MiB of Fast RAM, and the optional AmigaOS CPU support files from the local CD. The application's own Workbench drawer and **Icons > Open** action were used for the ordinary-icon checks.

## Inherited FontView launcher

Both stock 2.1.12 and development contain the same `System/FontView.info` Tool icon and have no corresponding application file. The vanilla 3.2.2.1 inventory contains neither. Selecting FontView and invoking Icons > Open produced the same Workbench “Unable to open your tool 'FontView'” requester in both guests. All four ARexx action return codes were 0, so the final Workbench result was checked on screen. [Stock failure](runtime/fontview-stock-2/fontview-stock-after.png) [Development failure](runtime/fontview-2/fontview-after.png) [Workbench action log](runtime/fontview-2/result/open.log)

## Installed icon inventory

The recursive inventory covered 403 `.info` files in Programs, Tools, Utilities, Prefs, System, and Internet. The 106 standard Tool icons included 91 with named targets and 15 with no same-name file. Fourteen of those are default or alternate artwork. FontView is the everyday launcher in that group. SetVNC, Shell, and Shell_VNC are Project icons and resolve through their configured local default tools. The three alternate iGame PNG images use the expected PNG signature. [Decoded icon inventory](workbench-icon-audit.json)

An earlier launcher harness attempt could not type the guest redirection character. The verified recheck moved redirection into an AmigaDOS script. The application outcome uses the actual guest window and task evidence.

Of the 209 standard Project icons, 169 resolved to a local default tool through explicit SYS:, C:, or PROGDIR: paths or the local command search path. The other project entries carry an empty default or use a separate assign or device. Those resolve separately when their configuration or media is available. [Project default-tool audit](project-default-tool-audit.json)

## Ordinary Workbench launches

Fifteen other programs started from their actual Workbench icons on separate cold copies. Thirteen displayed their interfaces. Amiga Explorer started its resident server, and ACDPlay reached its native requester for the unavailable `scsi.device` unit 1 LUN 0. The suite exercised startup and window creation. Media playback, transfers, disk operations, and CPU-specific binaries require separate checks.

| Program | Observed result | Capture |
| --- | --- | --- |
| DeliTracker | Opened | [WinUAE](runtime/delitracker-2/delitracker-after.png) |
| SongPlayer | Opened | [WinUAE](runtime/songplayer-2/songplayer-after.png) |
| Personal Paint | Opened | [WinUAE](runtime/ppaint-2/ppaint-after.png) |
| SuperDuper | Opened | [WinUAE](runtime/superduper-2/superduper-after.png) |
| ReOrg | Opened | [WinUAE](runtime/reorg-2/reorg-after.png) |
| DTView2 | Opened | [WinUAE](runtime/dtview2-2/dtview2-after.png) |
| ACDPlay | Started and reported the unavailable CD device | [WinUAE](runtime/acdplay-2/acdplay-after.png) |
| ABackup | Opened | [WinUAE](runtime/abackup/abackup-after.png) |
| Amiga Explorer | Started its resident server | [WinUAE](runtime/aexplorer/aexplorer-after.png) |
| FileX | Opened | [WinUAE](runtime/filex/filex-after.png) |
| JanoEditor | Opened | [WinUAE](runtime/janoeditor/janoeditor-after.png) |
| MiamiDx | Opened | [WinUAE](runtime/miamidx/miamidx-after.png) |
| TSgui | Opened | [WinUAE](runtime/tsgui/tsgui-after.png) |
| VirusZ | Opened | [WinUAE](runtime/virusz/virusz-after.png) |
| ADF2FMS | Opened | [WinUAE](runtime/adf2fms/adf2fms-after.png) |
| FontView | Missing executable on development | [WinUAE](runtime/fontview-2/fontview-after.png) |
| FontView | Same missing executable on stock | [WinUAE](runtime/fontview-stock-2/fontview-stock-after.png) |

[Native launch results](launch-results.json)

## Other shipped entry points

All five ToolsMenu additions were selected from the real Workbench Tools menu. File Manager opened Directory Opus, File Viewer opened MultiView, Text Editor opened TextEdit, Unarchiver opened Voodoo-X, and Help opened the AmigaOS 3.2 reference manual in MultiView. The Workbench Help launch creates an AmigaGuide task and labels the MultiView process as Background CLI. [File Manager](runtime/menu-manager/menu-manager-after.png) [File Viewer](runtime/menu-viewer/menu-viewer-after.png) [Text Editor](runtime/menu-editor/menu-editor-after.png) [Unarchiver](runtime/menu-unarchiver/menu-unarchiver-after.png) [Help](runtime/menu-help/menu-help-after.png)

The six remaining dock buttons were also exercised on separate copies. Directory Opus, SimpleFind, MultiView, TextEdit, and Voodoo-X opened their applications. The Shell_VNC project opened a ViNCEd AmigaShell and started Shell Process and VNC. The original task matcher expected a shorter process name, so the recorded window and actual process names establish that route. [Shell_VNC](runtime/shell-vnc/shell-vnc-after.png) [Shell_VNC tasks](runtime/shell-vnc/shell-vnc-tasks.log)
