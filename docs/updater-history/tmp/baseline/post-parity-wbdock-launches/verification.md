# SnoopDos, EaglePlayer, and iGame dock launches

The three buttons target the expected installed executables. Stock 2.1.12 and development at `bdff168` store the targets with Amiga protection mask 2, which blocks execution. On both copies, the real WBDock buttons showed the expected tooltip but left the application task absent. [Stock click results](runtime/stock-1/result.json) [Prior development click results](runtime/before-1/result.json)

Commit `0809d0b` sets `+e` for exactly those three targets in the installer and records protection mask 0 in the respective package manifests. The WBDock configuration, executable bytes, icons, and other metadata match the prior build. The local development ZIP differs from the prior ZIP at the installer member alone. A fresh WinUAE install from the verified AmigaOS 3.2.2.1 base cold-booted and matched all 8,698 expected entries with exactly the three protection changes. [Installer completion](installer-complete.png) [Closed install comparison](verification.json)

The fixed install opened each program by clicking its actual dock button on an A1200 with a Blizzard 1230 IV, a 68030 MMU, 64 MiB of Fast RAM, and the optional AmigaOS CPU libraries. The three tests used separate cold boots and captured the application windows and native tasks. [SnoopDos](runtime/fixed-snoopdos/snoopdos-after.png) [EaglePlayer](runtime/fixed-eagleplayer/eagleplayer-after.png) [iGame](runtime/fixed-igame/igame-after.png)

The separate playable copy was cloned from the user's original playground and received the same three protection changes. All other installed contents, metadata, and settings of that copy were checked against its source.
