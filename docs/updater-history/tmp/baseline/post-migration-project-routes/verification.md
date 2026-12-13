# Workbench project files and runtime defaults

The trials used disposable copies of a fresh development install in WinUAE 4.10.1 with the saved A1200 AGA profile, Kickstart 47.111 and a 68020/68882. AmigaOS 3.2.2.1 booted with fixture media read-only and socket emulation disabled.

## ARC, ARJ and ZOO projects

Each archive fixture had no companion icon on disk. Double-clicking its generated Workbench icon opened the selected archive in Voodoo-X. Extract All recovered the exact 1,670-byte member for each archive and the exact 42-byte nested ARJ member. The original ARC match remains in the DefIcons rule. The added alternative requires a stored header and an ARC suffix. A separate native probe applied the update twice and matched the expected preferences bytes, protection and comment. [Stored ARC](runtime/arc/project-open.png) [ARJ](runtime/arj/project-open.png) [ZOO](runtime/zoo/project-open.png) [Repeat probe](runtime/arc-patch-probe/result/arc-patch.log) [Original paired checks](../legacy-archive-commands/rebuilt/verification.md#paired-stock-entry-points)

## DMS projects

The generated Workbench icon passed `Probe.dms` to Voodoo-X. The trial stopped at viewing the selected archive, with the emulator's floppy drives empty. [Selected DMS archive](runtime/dms/project-open.png) [Original stock project](../amiga-archive-commands/rebuilt/stock-default-dms.png)

## Gui4Cli

Cold startup resolved `GUIs:` to the installed Programs drawer. The Shell launcher and Workbench project opened the same test gadget using that assign. Both versions wrote the expected action and close markers, and the engine accepted ARexx QUIT. Test files were removed after the trials. [Startup assign](runtime/gui/result/guis.log) [Shell window](runtime/gui/shell-gui.png) [Workbench project](runtime/gui/workbench-gui.png) [Original RAM assign checks](../post-migration-four-launchers/verification.md#gui4cli)

## DoMIME

The volatile `ENV:MIME.prefs` matched the installed profile after boot. The installed command opened the local `Read Me.txt` in MultiView. Closing the viewer normally returned code 0 on the replay. The unmapped suffix returned code 20 with a diagnostic. [Viewer window](runtime/mime/mime-viewer.png) [Shell log](runtime/mime/result/mime.log) [Normal exit log](runtime/gui/result/mime-return.log) [Original missing profile](../post-migration-offline-tools/verification.md#domime)

## Fresh development installation

The local development ZIP installed into a verified vanilla hardfile and then booted from that hardfile alone. The closed inventory matched all 8,697 expected paths, kinds, contents, protection masks and comments. Five additions and three installed-file replacements account for the full hardfile delta. The three replacements include the installer-generated DefIcons rule change, with its original Amiga protection and comment preserved. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime checks](install-verification.json) [Local commits](commits.json)
