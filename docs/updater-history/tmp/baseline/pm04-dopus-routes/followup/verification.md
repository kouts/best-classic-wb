# Directory Opus LhA, LZX and DMS and the Voodoo-X dock route

These four checks continue PM-04 on fresh copies of the previous six-file overlay. WinUAE 4.10.1 used the same A1200 profile with a 68020, Kickstart 47.111, 2 MiB Chip RAM, 128 MiB Z3 RAM and no FPU. The stock and rebuilt Batch 29 and 30 checks reproduce the original protection failures. [Original archive checks](../../amiga-archive-commands/rebuilt/verification.md#stock-and-rebuilt-smoke-checks) [Original dock checks](../../archiving/rebuilt/verification.md#wbdock) [Prior candidate](../candidate/install-verification.json)

## Voodoo-X from WBDock

Voodoo-X 1.5 opened from the shipped dock item after changing the executable's protection mask from 2 to 0. WinUAE captured the app window and the running Voodoo-X process. On the closed disk the executable was the only changed entry, and the change was confined to its protection mask. [Dock label](../followup-dock/voodoo-label.png) [App window](../followup-dock/voodoo-open.png) [Guest tasks](../followup-dock/voodoo-open-tasks.txt) [Disk verification](../followup-dock/verification.json)

## LhA, LZX and DMS through Arc Ext

The shipped **Arc Ext** button calls filetype User1. The checks used the Batch 30 archives, separate source and destination panes, and execute-enabled copies of `C:LhA`, `C:LZX` and the PM-03 DMS year-fix binary at `C:DMS`. Each command used the shipped 4,000-byte action stack. [Configured actions](../../amiga-archive-commands/launcher-trace.md) [DMS year fix](../../pm03-data-integrity/verification.md#dms-archive-year) [Input hashes](input-hashes.json)

| Filetype | Configured action | Closed output |
| --- | --- | --- |
| LhA | `LHA -M x {f}` | `PM04/lha/Marker.bin`, 1,832 bytes, exact SHA-256 match |
| LZX | `LZX x {f}` | `PM04/lzx/Marker.bin`, 1,832 bytes, exact SHA-256 match |
| DMS | `DMS write {f} TO {RsEnter device name:DF0:}` | Disposable DF1, 901,120 bytes, all 160 tracks match the source |

The DMS requester displayed DF0 by default. The trial set it to DF1 and supplied Return at the insert-disk prompt. DF0 remained write-protected. The DMS result covers the Directory Opus write path. The default DMS project argument in TSgui remains in PM-05. [LhA destination](../followup-archives/lha-return.png) [LZX destination](../followup-archives/lzx-return.png) [DMS device requester](../followup-archives/dms-device-prompt.png) [DF1 insert prompt](../followup-archives/dms-insert-prompt.png) [Closed-disk checks](../followup-archives/verification.json)

## Combined local install and cold boot

The four-file overlay was built from checksum-verified inputs and installed on a new copy of the preceding candidate. The overlay grants execute permission to LhA, LZX and Voodoo-X and installs the verified PM-03 DMS binary with execute permission. A separate WinUAE process cold-booted the result with the transport absent. The native FFS comparison matched the expected OS3.2 label and all 8,689 entries for path, entry type, size, bytes, protection and Amiga comments. The current overlay changed four paths, and the cumulative candidate differs from the original stock hardfile at 12 paths with zero additions or removals. Timestamps are outside this comparison. [Overlay manifest](candidate/manifest.json) [Full inventory comparison](candidate/install-verification.json) [Cold Workbench](../followup-cold/end.png)
