# PM-04 CharMap, NewMode and PowerSnap launches

Batch 13 reproduced the three execute-protection failures on stock. This batch clears the execute-disable bit on the three installed executables through the ordinary ZIP installer and records the intended masks in the package catalogue. The run uses disposable WinUAE 4.10.1 hardfiles with the A1200 AGA 68020 profile, Kickstart 47.111 and 128 MiB of Z3 RAM. [Stock reproduction and input evidence](../workbench-tools/rebuilt/verification.md#runtime-checks)

## CharMap

The installed Shell command opened the character table and exited with return code 0 when closed. The separate Workbench launch used WBLoad and the shipped tool icon. The table opened and accepted text in its string field. [Shell window](../pm04-dopus-routes/mapmode-shell-verified/charmap.png) [Shell result](../pm04-dopus-routes/mapmode-shell-verified/result/charmap-shell.txt) [Workbench window](../pm04-dopus-routes/mapmode-workbench/charmap-typed.png)

## NewMode

The installed commodity started through Shell and WBLoad. Left Alt+N opened the 3.9 settings. The initial missing-config requester matches the bundled guide for installs with no preferences. Saving in the Workbench trial created ENVARC:NewMode.config. A separate cold boot launched with that file in place, skipped the first-run requester and opened settings with the same hotkey. [Cold-boot desktop](../pm04-dopus-routes/mapmode-newmode-replay/newmode-after-reboot.png) [Settings after reboot](../pm04-dopus-routes/mapmode-newmode-replay/newmode-after-reboot-hotkey.png) [First-run requester](../pm04-dopus-routes/mapmode-workbench/newmode-first-run.png) [Settings window](../pm04-dopus-routes/mapmode-workbench/newmode-hotkey.png)

## PowerSnap

The installed Shell command returned 0 and Control+Left Alt+P opened the 2.2a settings. The separate Workbench launch used the shipped icon. Control+Left Alt+P opened the settings with All Fonts and Smart Space selected. A separate run selected PowerSnap in Exchange and opened the same settings through Show Interface. [Exchange selection](../pm04-dopus-routes/mapmode-exchange/exchange-powersnap-selected.png) [Exchange Show Interface](../pm04-dopus-routes/mapmode-exchange/powersnap-exchange.png) [Shell result](../pm04-dopus-routes/mapmode-shell-verified/result/powersnap-shell.txt) [Workbench hotkey](../pm04-dopus-routes/mapmode-workbench/powersnap-hotkey.png)

## Fresh development installation

A fresh copy of the vanilla AmigaOS 3.2.2.1 hardfile installed the rebuilt local ZIP in WinUAE 4.10.1 and cold-booted to Workbench with the reference media detached. This profile used the A1200 68020 and 68882 configuration.

The closed OS3.2 hardfile matched all 8,689 expected paths, contents, protection masks and comments. The three enables account for the full inventory delta. The protection-only trial preserved the original datestamps for the three affected files. The NewMode preferences created during verification stayed on the disposable Workbench trial disks. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory comparison](install-verification.json)
