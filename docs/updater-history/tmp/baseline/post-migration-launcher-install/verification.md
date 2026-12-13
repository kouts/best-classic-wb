# PM-04 ViNCEd, launch helpers and commodities

Candidate trials used WinUAE 4.10.1 with the A1200 68020 profile, Kickstart 47.111 and no FPU. Each used a disposable copy of the preceding development install. The original issue-log entries record the paired stock and rebuilt failures. [Original issue log](../../docs/post-migration-issues.md#execute-permission)

## SetVNC

The shipped `Prefs/SetVNC.info` project opened the ViNCEd preferences editor after enabling `C:SetVNC`. The project dispatch returned 0. [Editor](../pm04-dopus-routes/next-setvnc/launched.png) [Workbench log](../pm04-dopus-routes/next-setvnc/result/setvnc.txt)

## OpenDrawer

`C:OpenDrawer` returned 0 and displayed the requested RAM drawer. The customized Directory Opus **Opendir** button opened a separate drawer from the actual source pane through `C:Opendrawer {s}`. [Shell drawer](../pm04-dopus-routes/next-drawer/shell-opened.png) [Source pane](../pm04-dopus-routes/next-drawer/dopus-source.png) [Opendir result](../pm04-dopus-routes/next-drawer/dopus-opened.png)

## ClickNot

The execute-only trial retained DF0's no-click flag after cold startup. Its direct Shell invocation returned 20 even with a usable DF0. The original command keeps its return status at 20 through the drive loop. The checksum-guarded candidate clears the status only at the successful path that sets the no-click flag. The published executable's normal floppy loop and Workbench entry point still run. [Execute-only log](../pm04-dopus-routes/next-commodities/result/commodities.txt) [Reproducible candidate recipe](../pm04-dopus-routes/launchers-next/make-clicknot-test.py)

On a fresh boot with the corrected binary, the native probe saw no-click set. The test cleared and read back the flag before launching ClickNot through the installed Shell path. ClickNot returned 0, and a new read confirmed DF0's no-click state. [Cold-start and Shell probes](../pm04-dopus-routes/next-clicknot/result/clicknot.txt)

## ToolAlias

A disposable single-rule fixture mapped a nonexistent RAM pathname to the installed Version command. Native LoadSeg returned 5 before each launch and 0 after both direct Shell startup and the shipped Workbench icon via WBLoad. The rule only lived on the test disks. The documented ToolsMenu hotkey conflict remains in PM-05. [Shell proof](../pm04-dopus-routes/next-commodities/result/commodities.txt) [Workbench proof](../pm04-dopus-routes/next-commodities-wb/result/workbench.txt)

## OpenURL Preferences

The shipped `Prefs/OpenURL.info` icon opened the MUI preferences editor on the candidate. Workbench and the script both returned 0. The browser list showed the six disabled stock entries and no preferences were saved. The earlier harness attempt dropped the first letter of Execute. The replay used padded input and verified the intended icon. [Preferences window](../pm04-dopus-routes/next-openurl-prefs-retry/launched.png) [Workbench log](../pm04-dopus-routes/next-openurl-prefs-retry/result/openurl.txt)

## WBRun

The installed command delivered the local AmigaGuide argument to MultiView. The test read the expected text in the viewer, checked that the completion marker was absent while it was open, then closed MultiView with Right Amiga+Q. The `SYNC` command returned 0. The earlier mouse click landed below the close gadget and left the viewer open. [Guide](../pm04-dopus-routes/next-wbrun-retry/guide.png) [Return log](../pm04-dopus-routes/next-wbrun-retry/result/wbrun.txt) [Closed runtime inventory](trial-verification.json)

## Fresh development installation

The normal installer ran from a locally built ZIP on a verified copy of vanilla AmigaOS 3.2.2.1 using the saved A1200 68020/68882 reference profile. A new WinUAE process reached Workbench with the installer media detached. The closed OS3.2 volume matched all 8,689 expected paths, entry types, file bytes, Amiga protection masks and comments. Six paths differ from the preceding development install, including the corrected ClickNot binary. The two changed ZIP members are the installer and ClickNot. [Installer completion](completion-check.png) [Cold Workbench](rebooted-workbench.png) [Closed install comparison](install-verification.json)

Local commit `c0832aa`.
