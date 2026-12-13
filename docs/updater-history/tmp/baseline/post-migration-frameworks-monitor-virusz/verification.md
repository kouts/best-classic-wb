# XAD, XFD, PM and VirusZ post-migration checks

The paired migration checks reproduced execution failures in the 2.1.12 install. These four batches update the installed protection flags in the normal ZIP installer and package catalogue. The runtime checks used disposable copies of the fresh installation in WinUAE 4.10.1 with the A1200 AGA 68020/68882 configuration and read-only input fixtures.

## XAD

All eight installed archive commands were exercised. ZIP and TAR extraction recovered the exact fixture bytes. The external BZip2 client was recognized and reported unknown with NOEXTERN. xad2lha converted the ZIP to LhA, the independent LhA check passed, and xadUnFileM recovered both members. xadUnDisk recovered the complete 901,120-byte floppy image from DMS. xadUnF ran directly as an AmigaDOS script and listed the two members of a fixture divided into two pieces. [Guest log](runtime/xad/result/xad.log) [Script launch](runtime/xad/result/xad-wrapper.log) [Original archive fixtures](../archiving/rebuilt/verification.md#workbench-and-command-checks)

## XFD

All seven installed commands ran. xfdDecrunch recovered the exact GZip marker, and the NOEXTERN control produced no output. xfdDecrunchAddr, xfdScan and xfdUnlink were exercised on plain input as controls. xfdPatch installed and removed its LoadSeg patch on the disposable guest. The benign return-only executable returned 0 while the patch was active and after removal. [GZip and NOEXTERN checks](runtime/xfd/result/xfd.log) [Address input control](runtime/xfd/result/address.log) [Scan control](runtime/xfd/result/scan.log) [Unlink control](runtime/xfd/result/unlink.log) [Patch lifecycle](runtime/xfd/result/patch.log)

## PM

The installed Shell command opened the CPU Usage Monitor, displayed changing readings and returned 0 when closed. A second launch through the shipped Workbench icon via WBLoad opened the same monitor. [Shell window](runtime/pm-recheck/pm-shell.png) [Updated reading](runtime/pm-recheck/pm-shell-updating.png) [Workbench window](runtime/pm-recheck/pm-workbench.png)

## VirusZ

The installed Shell path opened VirusZ III and loaded xvs 33.47. The Job Monitor scanned the retained 40-byte clean fixture, reported one file and found no malicious files. A separate boot opened Directory Opus from WBDock and started VirusZ through the shipped AntiVirus button. [Shell and xvs results](runtime/virusz/result/virusz.log) [Clean-file result](runtime/virusz/virusz-statistics.png) [Directory Opus task proof](runtime/viruszdopus/antivirus-action-tasks.txt)

## Fresh development installation

The local development ZIP installed on a fresh AmigaOS 3.2.2.1 hardfile and booted into Workbench with the installer media detached. The closed OS3.2 inventory matched all 8,689 expected paths, contents, protection masks and comments. The 17 permission changes include execute permission on every affected path and the script flag on xadUnF. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime checks](install-verification.json) [Local commits](commits.json)
