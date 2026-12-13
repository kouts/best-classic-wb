# iGame 2.6.1 overlay replay

The narrowed overlay installed on a fresh disposable copy of the stock 2.1.12 hardfile. After a cold boot with the transport detached, the closed OS3.2 volume matched all 8,692 expected entries. All 19 untouched iGame package files retained their modification timestamps. A separate copy launched iGame 2.6.1 through WBLoad.

## Transport and installation

The builder regenerated the reviewed proposal from the complete stock image, staged manifest and archive. It included only the 15 added or changed files and the explicitly added Portuguese catalog drawer. Its only recursive copy targets that new drawer. The copy commands omit the unchanged iGame icons, gameslist.csv and both MUI configuration files. The parent directories in the transport provide the hierarchy for the copied files. [Reviewed proposal](../../../update-diff.json) [Transport inventory](transport-inventory.json) [Guest installer](install-script.txt)

WinUAE 4.10.1 booted the disposable stock copy with writable DH0 and the read-only BCWB-Package transport mounted at boot priority -128. Workbench Execute ran `Execute BCWB-Package:Install`. The guest reported package installation complete. After WinUAE closed, the replay booted DH0 alone and reached Workbench. The emulator then closed before the whole-image comparison. [Live install mounts](install-mounts.txt) [Workbench before installation](install-workbench.png) [Execute command](install-command.png) [Installer result](install-result.png) [Cold boot mounts](reboot-mounts.txt) [Cold boot Workbench](reboot-workbench.png)

Verification matched the complete expected inventory by literal path, type, file size and SHA-256, protection and comment. The observed diff was 13 changed files, two added files, one added drawer, and zero removals. A separate check compared the raw Amiga days, minutes and ticks for all 19 untouched package files with the stock image and found zero timestamp differences. The timestamp check covers files. [Installed diff](installed-verification.json) [Untouched file timestamps](untouched-file-timestamps.json) [Final hardfile hashes](final-hashes.txt)

## Workbench smoke

The 68020 NoFPU smoke profile booted a separate copy of the verified candidate. Workbench ran the Batch 45 WBLoad launcher script from a read-only fixture mount. The guest displayed iGame 2.6.1 (2026-05-03) and Total 0 games. WinUAE closed after capture. The earlier full-manifest run contains the paired stock 2.4.6 and candidate 2.6.1 launch and file probes, the optional Urltext.mcc observations, and GuiGfx preview captures. [Overlay replay launch](candidate-normal.png) [Earlier paired Workbench and GuiGfx evidence](../../retry/evidence/verification.md)
