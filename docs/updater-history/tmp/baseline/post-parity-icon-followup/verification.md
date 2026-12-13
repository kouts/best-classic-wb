# Workbench icon follow-up

The recursive audit on `c6aa727` found PrepCard and wbex blocked and could not confirm the SPELLARIUM preset. The PrepCard and wbex files and protection matched stock 2.1.12. Commit `5fd9b53` resolves the three findings. [Original audit](../post-parity-all-icons/verification.md) [Stock file comparison](../post-parity-all-icons/stock-comparison.json)

## PrepCard

Workbench treated the shipped launcher as a Project with no Default Tool. Changing the DiskObject type from Project to Tool changes one byte and preserves the original icon artwork. The Tool launches the installed AmigaOS PrepCard. The disposable A1200 guest has no PCMCIA card, so PrepCard shows its normal “No card inserted” state. [Original Workbench failure](../post-parity-all-icons/runtime-project/214/after.png) [Fresh install launch](../post-parity-all-icons/runtime-icon-fix-fresh/214/after.png)

## WBDock SDK helper

The upstream wbex example icon specified `TOOL=sources:wbtest`. The pinned WBDock archive contains wbex and SDK sources but no wbtest executable. The development ZIP omits the example icon and moves the original wbex bytes to `Expansion/WBDock2/SDK/wbex`. The ZIP attributes come from the old member and the installer preserves the helper's Amiga protection and comment. [Original sources requester](../post-parity-all-icons/runtime-tool/008/after.png) [Fresh install WBDock drawer](../post-parity-all-icons/runtime-icon-fix-fresh/206/before.png)

## SPELLARIUM

Closing the normal dock through its ARexx port allowed the original preset to render at the bottom. With both instances running, they occupied the same area even in the candidate with a larger bottom margin. The fix changes only `POSITION=B` to `POSITION=T` in the preset icon. Opening SPELLARIUM then shows its wood dock at the top and the normal startup dock at the bottom. ARexx `GETPOS` reports Y 16 through 78 for SPELLARIUM and Y 455 through 511 for the startup dock. The preset partly covers the NewMeter display while open on the 640-pixel-wide Workbench. [Original preset by itself](../post-parity-all-icons/runtime-spellarium-alone/206/after.png) [Bottom placement probe](../post-parity-all-icons/runtime-icon-fix-pilot/206/menu-probe.txt) [Both docks after a fresh install](../post-parity-all-icons/runtime-icon-fix-fresh/206/after.png) [Window positions](../post-parity-all-icons/runtime-icon-fix-fresh/206/menu-probe.txt)

## Fresh install

The local 3,470-file distribution installed on a checksum-verified AmigaOS 3.2.2.1 hardfile in WinUAE and reached Workbench after a separate cold boot from the hardfile alone. The closed disk had all 8,700 expected entries. The exact differences from `c6aa727` were the two edited icons, the move of wbex and the removed example icon. WBDock and the Workbench icon catalogue passed verification for contents, protection and comments. On disposable copies of that install, Workbench invoked the changed icons via Icons → Open on the A1200 Blizzard 1230 IV profile with the optional CPU libraries present. [Installer completion](installer-complete.png) [Cold boot](rebooted-workbench.png) [ZIP and disk comparison](verification.json) [Launch results](../post-parity-all-icons/runtime-icon-fix-fresh/results.json)
