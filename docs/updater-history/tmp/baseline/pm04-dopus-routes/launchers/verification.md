# PM-04 launcher and startup permission checks

WinUAE 4.10.1 ran the retained A1200 profile with a 68020, Kickstart 47.111, 2 MiB Chip RAM, 128 MiB Z3 RAM and no FPU. The stock control and candidate trials each used a disposable hardfile. The candidate applied native `Protect +e` to six programs on a new copy of the preceding PM-04 build. Each route then cold-booted a separate copy. [Permission script](../media/pm04-launch-install) [Previous candidate](../followup/candidate/install-verification.json)

## FBlitGUI

Stock returned 10 at the shipped protection. The candidate opened FBlitGUI 3.18 through Workbench Execute and displayed the active FBlit 3.79 configuration. The trial left the editor open without saving. [Stock control](../launch-stock/result/stock.txt) [Opened FBlitGUI](../launch-startup/fblit-gui.png)

## ABackup Preferences

The main window opened through WBLoad. Clicking Preferences opened the ABackup Preferences window using the execute-enabled `SYS:Prefs/ABackup`. The trial made no preference save. [Main window](../launch-abackup/abackup-before.png) [Preferences from main window](../launch-abackup/abackup-preferences.png) [Guest tasks](../launch-abackup/abackup-preferences-tasks.txt)

## TitleShadow and FText

On stock, the port probe returned 5 for missing `TSPORT`. In the candidate, ordinary startup launched TitleShadow and the probe returned 0 before any GUI action. The FPPrefs port stayed present. [Stock probe](../launch-stock/result/stock.txt) [Cold startup probes](../launch-chain/result/chain.txt)

The original FText probe checked only the first target of `graphics.library/Text()`. It returned 5 with TitleShadow active. The pinned TitleShadow code installs a wrapper and saves the previous target. Its drawing and pass-through paths both call that target. The follow-up read-only WinUAE probe confirmed the live first target was the TitleShadow wrapper and its saved target carried the FText signature. [Probe generator](make-title-chain-probe.py) [Live chain evidence](../launch-chain/result/chain.txt)

## Processfile on TXT and HTML

The installed script displayed both known TXT lines in MultiView. The HTML action reached the execute-enabled OpenURL with the stock configuration. OpenURL reported that it could not launch a browser, and the script still returned 0. A direct OpenURL check reported that it could not find a browser port. The shipped profile has all six browser entries disabled. [TXT result](../launch-process/process-text.png) [HTML stock-profile result](../launch-process/result/process-default.txt) [Direct OpenURL result](../launch-process/result/openurl-default.txt) [Profile evidence](../../launch-helpers/rebuilt/verification.md#release-and-installed-ownership)

A separate cold trial used the previously checked RAM-only profile and local IBROWSE ARexx receiver. The installed Processfile script delivered `SHOW`, `SCREENTOFRONT` and `GOTOURL "file://localhost/RAM Disk:Batch10.html"`. This verifies local URL dispatch. Browser setup and rendering remain open, as does Processfile's success return when OpenURL fails. The separate HTML trial avoided the exploratory pass's missed MultiView close click. [Receiver messages](../launch-process-retry/result/browser.txt) [HTML trial return](../launch-process-retry/result/process-html.txt)

## JanoEditor General prefs

The in-editor General prefs shortcut opened the JanoPrefs Main setup window with the existing tab width of eight. The guest task output names JanoPrefs under the editor's command invocation. The first harness pass waited for synchronous WBLoad to return while JanoEditor was still open. Launching WBLoad in the background let the harness issue the actual in-editor action. The trial made no preference save. [JanoEditor before the shortcut](../launch-jano-retry/jano-before.png) [General prefs window](../launch-jano-retry/jano-general-prefs.png) [Guest tasks](../launch-jano-retry/jano-general-prefs-tasks.txt)

## WHDLoad from Shell and Workbench

The stock hardfile returned 10 on the direct Shell invocation. With `C:WHDLoad` execute-enabled, both the Shell and the existing WBLoad route reached the retained 1943 title screen and returned to Workbench with return code 0. The Shell trial used decimal `QUITKEY=89` and F10. The Workbench trial used the fixture icon's raw quit key `$5d`. The exploratory Shell attempt passed a hexadecimal value and hit AmigaDOS's bad-number error. [Stock control](../launch-stock/result/stock.txt) [Shell title](../launch-whd-direct/whd-direct-title.png) [Shell return](../launch-whd-direct/result/whd-direct.txt) [WBLoad title](../launch-whd/whd-wb-title.png) [WBLoad return](../launch-whd/result/whd-wb.txt) [Installed option help](../../../../src/BestClassicWB/BCWB_Files/Expansion/WHDLoad/Docs/en/opt.html)

## Closed candidate inventory

The candidate matched all 8,689 entries and the OS3.2 label. Compared with the preceding candidate, only six execute permissions changed. The six programs kept the same bytes, comments and native Amiga modification date stamps. The complete candidate differs from the original stock hardfile at the 18 paths covered by all accumulated trial changes. [Native inventory evidence](install-verification.json)
