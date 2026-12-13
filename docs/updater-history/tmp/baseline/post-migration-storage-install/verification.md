# PM-04 SCSIMounter, CardPatch and CardReset launches

Batches 24 and 25 reproduced execute failures on stock. This batch enables the three installed executables through the ordinary ZIP installer and records the intended masks in the package catalogue. The runtime checks used copies of the fresh development hardfile in WinUAE 4.10.1 with the A1200 AGA 68020 and 68882 configuration. The emulated RDB and SRAM fixtures were read-only and retained their SHA-256 hashes. [Batch 24 stock evidence](../storage-and-cards/rebuilt/verification.md#runtime-on-disposable-copies) [Batch 25 stock evidence](../card-and-removable-media/rebuilt/verification.md#cardreset)

## SCSIMounter

The installed Shell command found the ready SCSI Direct target on uaehf.device unit 1. It mounted the permitted RDB partition as the read-only B24Fixture volume and returned 0. The 51-byte marker matched the fixture by SHA-256. With the no-automount RDB flag set, the installed command still found the ready target and left B24 unmounted. WBLoad separately opened the shipped SCSIMounter 2.03 selector. [Mount log](runtime/main/result/scsimounter.log) [No-automount control](runtime/control/result/scsimounter.log) [Workbench selector](runtime/main/scsimounter-workbench.png)

## CardPatch

The installed Shell command returned 0 and started the CardPatch task. The slot detected the emulated SRAM card and read its CISTPL_DEVICE tuple both before and after the patch. [CardPatch checks](runtime/main/result/cardpatch.log)

## CardReset

The installed Shell command returned 0 for zero ticks, 50 ticks and 50 ticks with FORCE. The serialized observer saw the two Gayle interrupt bits go from clear to set to clear for the two 50-tick runs. The idle and zero-tick controls recorded no pulse. The emulated SRAM card stayed detectable and its CIS stayed readable. Physical card timing, hotplug and behavior with another task holding the card remain outside this check. [CardReset checks](runtime/main/result/cardreset.log)

## Fresh development installation

A fresh copy of the vanilla AmigaOS 3.2.2.1 hardfile installed the rebuilt local ZIP and cold-booted to Workbench with the installer media detached. The closed OS3.2 hardfile matched all 8,689 expected paths, contents, protection masks and comments. The three execute permissions account for the full inventory delta. Both closed runtime hardfiles matched the fresh installation inventory. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime comparison](install-verification.json)
