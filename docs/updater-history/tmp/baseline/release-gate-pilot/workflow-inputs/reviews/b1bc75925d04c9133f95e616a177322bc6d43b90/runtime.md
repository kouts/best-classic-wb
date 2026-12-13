# BestClassicWB 2.2.0 WinUAE release review

Release commit: b1bc75925d04c9133f95e616a177322bc6d43b90
WinUAE execution evidence: f67250db9bf35a6bc45eb08289144b703e350aa7. The release commit adds only documentation. This review reuses the recorded WinUAE run and closes the gate against the same tested ZIP and hardfiles.
Tested ZIP SHA-256: e4ec5c59882287fbea8f6484922a75e068f1bd7c1f40625d8bfd30dcae8e6143

## Fresh install and inventory

WinUAE 4.10.1 installed this ZIP on a fresh AmigaOS 3.2.2.1 hardfile on the A1200/68020 profile. A separate boot with only the installed disk reached Workbench. The closed OS3.2 volume matched all 8,700 expected entries, including contents, Amiga protection and comments.

## A1200/68020 smoke test

On 22 November 2026, WinUAE 4.10.1 booted a disposable clone of the verified development hardfile. The emulator reported 68020 and 68882, and only the disposable DH0 was mounted. The profile uses Kickstart 47.111, 2 MiB Chip RAM and 128 MiB Z3 RAM. Workbench opened without a CPU-library prompt. Clicking the actual iGame button in WBDock opened the shipped iGame 2.4.6 window and started its process. The guest was left running with iGame visible. [Profile and mount](profile-smoke.log) [WinUAE task list](igame-tasks.log)

## Accelerator compatibility

The separate Blizzard 1230 IV profile cold-booted a copy of the fresh ZIP installation and opened iGame 2.4.6 through WBDock with the optional AmigaOS CPU/MMU libraries installed. The earlier library-free boot stall remains tracked separately. The A1200/68020 result above is the routine release smoke check.
