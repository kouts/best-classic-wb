# Optional 68030 CPU support in WinUAE

## Setup and controls

The trials used WinUAE 4.10.1 with the A1200 AGA, Kickstart 47.111 and Blizzard 1230 IV profile. The 68030, 68882, 64 MiB of accelerator Fast RAM and disabled JIT carried forward from the earlier accelerator comparison. The emulator's 68030 MMU was enabled for every trial in this comparison. [Prior accelerator comparison](../post-migration-compatibility/verification.md#a1200-and-blizzard-1230-iv-in-winuae) [Profile query](runtime/development-with-fblit-2/profile-query.log)

Each boot started a new WinUAE process with a disposable copy of the stock 2.1.12 hardfile or the development hardfile at `6d72ba8`. The library-enabled copies received three exact members from the optional MMULibs floppy on the local AmigaOS 3.2 CD. The file set matches the CD's CPU FAQ and keeps the shipped `SetPatch` call. [Optional floppy inventory](source/mmulibs-inventory.json)

| Member | Version |
| --- | --- |
| `Libs/68030.library` | 46.6 |
| `Libs/680x0.library` | 46.1 |
| `Libs/mmu.library` | 46.21 |

The common probe recorded the original startup `CPU CHECKINSTALL` return code, confirmed `LoadWB`, captured the guest's CPU and memory reports, and sent a Workbench ARexx drawer request after an eight-second guest delay. The host acknowledged the CPU warning only when the captured return code was 5. The final screenshots were taken five seconds after a drawer reply or after a bounded wait. The elapsed times include the probe and its delays. They describe the test runs. [Probe command](media/probe) [Hardfile checks and results](verification.json)

Two trial-1 copies supplied preliminary CPU status only. Their drawer probe used the wrong path for RX. The corrected probe uses the guest's existing command path, and the final comparison uses the subsequent trials.

## CPU warning

All six library-enabled boots returned 0 from `CPU CHECKINSTALL`, continued without a keypress, and reported `68030-MMU` from the guest's CPU command. All four library-free controls returned 5 and resumed after Return. Workbench and FBlit appeared in the task list for every trial. [Library-enabled CPU report](runtime/development-with-fblit-4/result/cpu.log) [Library-free warning](runtime/development-without-fblit-3/cpu-warning.png)

## Workbench startup

| Install | Library-free control | Optional MMULibs installed |
| --- | --- | --- |
| Stock 2.1.12 | 2 of 2 opened the test drawer after Return | 3 of 3 opened the drawer |
| Development at `6d72ba8` | 0 of 2 opened the drawer after Return | 3 of 3 opened the drawer |

The six library-enabled boots drew the desktop and test drawer, returned 0 to the ARexx request, and showed no requester in the final captures. Both library-free development copies reached `LoadWB` and had a Workbench task. The screen stayed gray and the drawer request received no reply within 28 seconds of `LoadWB`. The two library-free stock controls drew the desktop and returned 0. [Passing stock control](runtime/stock-without-fblit-3/final.png) [Stalled development control](runtime/development-without-fblit-3/final.png) [Passing development setup](runtime/development-with-fblit-4/final.png)

The optional CPU support files provide a verified workaround for the tested WinUAE profile. The cause of the library-free stall remains open. The earlier accelerator comparison also recorded a stock stall under its original profile. FBlit ran in every trial here. [Prior stock stall](../post-migration-compatibility/runtime/accelerator-stock-startup/accelerator-boot-poll.png)

All ten closed test images matched their source inventory apart from the startup probe and, in the library-enabled copies, the three expected library files. The added files retained the original Amiga protection, comments, timestamps, and content. Their allocation bitmap entries were verified. The stock and development source hardfile hashes stayed constant and the CPU libraries remain optional for BCWB. [Full closed-image checks](verification.json)
