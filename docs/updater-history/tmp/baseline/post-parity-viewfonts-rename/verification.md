# ViewFonts launcher rename

Local commit `c6aa727` renames the executable and the original BCWB Tool icon to `SYS:System/ViewFonts` and `SYS:System/ViewFonts.info`. Their contents and Amiga protection flags match the earlier paths. Workbench's Rename action also applied the new label in the separate interactive review session. [Live review screenshot](../post-parity-viewfonts-review/renamed-icon.png)

A fresh AmigaOS 3.2.2.1 install cold-booted with both test volumes detached. All 8,701 entries matched the expected inventory. Only the two launcher paths changed from the previous development install. The package checks verified all three ViewFonts files and 155 files across the Workbench icon catalogue. [Installer completion](installer-complete.png) [Cold boot](rebooted-workbench.png) [Inventory comparison](verification.json)

On a copy of that fresh install, the A1200 Blizzard 1230 IV profile opened the renamed icon through Workbench Icons → Open. ViewFonts 2.02 rendered CGTimes and Courier, browsed the alternate fixture while leaving `FONTS:` directed to `OS3.2:Fonts`, and opened the installed help. [Workbench route](launch-result/open.log) [Outline](viewfonts-cgtimes.png) [Bitmap](viewfonts-bitmap.png) [Assignment check](launch-result/fonts-during.log) [Online help](viewfonts-help.png)
