# Batch 37 ownership and caller trace

| Package | Literal installed paths | Stock identity |
| --- | --- | --- |
| Gui4Cli and Gui | `C/Gui`, `C/Gui4Cli`, `Locale/Help/english/Gui4Cli-update.readme` | Interpreter 3.8.5, June 2000. The launcher has no independent version tag and matches the copy included in both the 3.8 package and 3.8.5 update. |
| GTLayout | `Libs/gtlayout.library` | 47.1 (11 October 1999), optimized 68020/030/040/060. |
| ReqTools | `Libs/reqtools.library` | Release 2.9, library 38.1436 (20 February 1997). |

All five files have protection mask 2 and empty Amiga comments. The shared installed ancestors `C`, `Libs`, `Locale`, `Locale/Help`, and `Locale/Help/english` have mask 0 and empty comments. Each manifest owns only the listed files. The stock `L:` drawer contains no GTLayout or ReqTools member. [Full metadata and SHA-256 comparisons](archive-comparison.json)

## Gui4Cli

The update readme directs users to put both `Gui` and `Gui4Cli` in `C:`. The full archive guide documents starting scripts with `Run Gui SomeGuiName.gc` or a Workbench project icon whose default tool is `Gui`. `C:Gui` resolves the interpreter as `Gui4Cli` on the Shell path or under `GUIs:`. The interpreter also references `GUIs:Gui4Cli.prefs` and its optional preferences GUI. Stock payload and post-install names, startup/user-startup scripts, installed ARexx scripts, WBStartup inventory and shipped binary/text references show no installed G4C script, project icon, preferences file, `GUIs:` assign or boot-time invocation. The local fixture and project icon come from the test share. [Aminet update](https://se.aminet.net/dev/gui/gui4cli-update.lha) [Full archive and guide](https://se.aminet.net/dev/gui/gui4cli.lha)

## GTLayout

`SYS:Prefs/MagicMenuPrefs` 2.35 contains the `gtlayout.library` name and v37 requirement. The prefs editor and its icon, `ENVARC:MagicMenu.prefs`, the English guide, and the MagicMenu WBStartup commodity and icon are owned by MagicMenu. The library itself is a public `LIBS:` dependency. Workbench or WBLoad can open the shipped preferences editor. MiamiDx's guide also describes a GTLayout front end, but BCWB installs the MUI variant. `ENVARC:MIAMI/GUI` contains the literal three bytes `MUI` and belongs to MiamiDx with the private MUI modules and startup assign. [MagicMenu manifest](../../../packages/magicmenu.json) [MiamiDx manifest](../../../packages/miamidx.json)

The 118,208-byte optimized binary bundled under `MagicMenu/libs` is the exact installed copy. The current standalone Aminet 47.2 builds, the Miami32b GTLayout bundle, and BetterWB's GTLayout copy have different hashes. The standalone 47.1 archive was not found. [Pinned MagicMenu II archive](https://aminet.net/util/wb/MagicMenu_II.lha) [Standalone GTLayout archive](https://se.aminet.net/dev/gui/gtlayout.lha)

## ReqTools

`SYS:WBStartup/Copper-Demon` contains the `reqtools.library` v38 minimum and the shipped Copper-Demon guide describes its asynchronous requests. Workbench starts the commodity via its own icon with `STARTPRI=80`, `DONOTWAIT`, and inactive parenthesized POPUP and POPKEY tooltypes. The built-in shortcut uses Shift+Alt+C. Copper-Demon retains its own startup files, `S:Copper-Demon.prefs`, presets, and Expansion presets, icons, and guide for Batch 39. FileX, VirusZ, ADF2FMS, EaglePlayer, PowerSnap, ABackup, WHDLoad, PowerPacker, Crunch-Mania and the MiamiDx family also reference ReqTools by binary, documentation or both. Those caller routes retain their existing owners. BCWB has no standalone ReqTools preferences editor, preference icon, `ENV:ReqTools.prefs` seed, additional ReqTools localisation or support scripts. [ReqTools 2.9 archive](https://se.aminet.net/util/libs/ReqToolsUsr.lha)

The pinned ReqTools user archive supplies the exact 46,148-byte library. The cached BetterWB3 ZIP has the same copy. ReqToolsLib 39.3 and Reqtools-Wide differ. [Compared archive members and hashes](archive-comparison.json)
