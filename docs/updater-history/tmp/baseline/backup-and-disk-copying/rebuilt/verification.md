# Batch 20 verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The three manifests cover 35 files and four drawers. In total, 20 files match direct archive members by SHA-256. Fifteen checked BCWB files preserve the 13 icons, the customized ABackup profile and the stock ReOrg executable. Every file retains protection mask 2, each drawer retains mask 0, and all comments are empty. [Archive comparison](../archive-comparison.json) [Installed inventory](../../installed-additions.json) [Package coverage](../../package-coverage.json)

| Package | Files and drawers | Exact archive members and BCWB inputs |
| --- | --- | --- |
| ABackup 5.22 | 10 files, one drawer | Aminet supplies the application, ABackupPrefs 38.4 and both English guides. The stock editor is named SYS:Prefs/ABackup. The guides are installed beside the application. Five BCWB icons and the customized ENVARC:ABackup.prefs retain their checked source. [Inventory](../abackup-installed.json) |
| SuperDuper 3.13 | 14 files, one drawer | Aminet's SD3V13.lha supplies SD (embedded 37.13), README, all three helpers and the other five documents. The archive's README describes 3.11. SDBootInstall identifies as 37.1, while SetTDDelay and ToggleClick identify as 37.3. Four icons come from BCWB. [Inventory](../superduper-installed.json) |
| ReOrg 3.11 | 11 files, two drawers | The public 3.1 release supplies both English drawer documents, the English guide, ReOrg.prefs, ReOrg.asc and ReOrg.brain 1.04. Checked BCWB supplies the 3.11 executable and four icons. The installed English guide is beside the executable. [Inventory](../reorg-installed.json) |

## Installed boundaries

The package entries own the three Programs trees and adjacent drawer icons, with ABackup additionally owning its editor, editor icon, and archived settings. The stock installer copies the payload to SYS:. The shared startup sequence exposes ENVARC in ENV:. The application archives' Installer scripts are outside the stock installer flow. No package-specific startup hook, system command, library, or language catalog belongs to these entries. Other consumers of the SuperDuper archive format, including Voodoo-X and xadmaster, retain their current ownership. No duplicate non-icon hash or catalogue path extended the boundary. [Installed content references](../installed-references.json)

## Fresh install and reboot

The package transports each verified against their manifests and the stock hardfile. The full local rebuild produced 3,459 stock-matching files, including 2,373 from the catalogue. Its ZIP was mounted directly as Reference:BCWB.zip with the shared Install wrapper and UnZip on a read-only host mount. The writable 100 MiB HDF began as an exact copy of the established vanilla disk. The transport displayed the known missing-TZ warning. The installer reached its completion message. After reboot to Workbench and emulator exit, all 8,689 installed entries matched stock for label, paths, types, bytes, protection and comments. The final ledger traced 3,813 additions or changes against vanilla. The three package checks also passed on the installed disk. Modification times are outside the stock parity comparison. [Installer confirmation](install-confirmation.png) [Installer completion](install-latest.png) [Rebooted Workbench](rebooted-workbench.png) [Full parity report](installed-parity.json) [Source ledger](media/BCWB.sources.json)

## Workbench smoke checks

The rebuilt and published stock installs ran in separate disposable HDFs with A1200 68020 profiles, networking disabled, and one read-only Reference mount. The only floppies exposed were a generated DF0 source fixture and a dedicated DF1 target for each guest. ABackup's backup and restore destinations were entirely in RAM. The HDFs received the test evidence in a dedicated Batch20Smoke drawer. The parity HDF, vanilla reference and stock reference were closed during the runtime tests.

**ABackup.** Double-clicking its Workbench icon opened the 5.22 main window on both guests. The main-window Preferences button left the editor closed on each. Double-clicking the independent Prefs icon opened ABackupPrefs on each and Cancel exited without saving. The ENV copy of the shipped preferences matched ENVARC by SHA-256. A RAM copy of ABackup with execution enabled made a 3,072-byte file archive and restored two files in RAM, with return code 0 from each operation. The exported fixture matched the input SHA-256 and the restored listing showed its original comment. Direct Shell launches of the installed ABackup and SetTDDelay reported missing execute permission and returned 10 on both copies. [Rebuilt Preferences button](rebuilt-abackup-preferences-recheck.png) [Stock Preferences button](stock-abackup-preferences-button.png) [Rebuilt standalone editor](rebuilt-prefs-icon.png) [Stock standalone editor](stock-prefs-icon.png) [Rebuilt backup log](rebuilt-guest-output/abackup-test.log) [Stock backup log](stock-guest-output/abackup-test.log) [Issue log](../../../docs/post-migration-issues.md#execute-permission)

**SuperDuper.** Double-clicking the installed icon opened 3.13. Disk2Disk mode selected only DF0 as source and DF1 as destination. Verify was enabled and Date was disabled. Each target ADF matched the read-only source byte-for-byte after the copy. The file and volume label were readable from the copied image. [Rebuilt copy settings](rebuilt-superduper-copy-settings.png) [Stock copy settings](stock-superduper-copy-settings.png) [Rebuilt result](rebuilt-superduper-copy-result.png) [Stock result](stock-superduper-copy-result.png) [Fixture validation](smoke-validation.log)

**ReOrg.** Double-clicking the installed icon opened 3.11 and showed the disposable floppy labels. The Help key opened the bundled English guide on both copies. Smoke testing covered launch, disk enumeration, and help. No disk optimization was run. In a separate research step on the smoke guests, the publisher's spatch applied the 3.11 patch to the 3.1 executable in RAM. The result had SHA-256 81f2124b16a087eded81f841ce2ea4603b8b11c1d41e6c690d6e87d7282261bd, equal to the checked BCWB executable. The manifest uses that checked file so the host build can run without an Amiga patch step. [Rebuilt launch](rebuilt-reorg-icon.png) [Stock launch](stock-reorg-icon.png) [Rebuilt help](rebuilt-reorg-help.png) [Stock help](stock-reorg-help.png) [Patch input hashes](../archive-comparison.json) [Guest patch script](smoke-media/reorg-patch)

The installed paths held the same bytes and metadata after testing. Each smoke HDF gained only the evidence drawer and its files. [Rebuilt disk diff](rebuilt-smoke-diff.json) [Stock disk diff](stock-smoke-diff.json) [Input and output hashes](run-inputs.json)

## Reproduce the build

From the repository root in PowerShell, use the existing package environment, 7-Zip and the Amiga LZX CLI on PATH. Use unused output filenames.

~~~powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/backup-and-disk-copying/rebuilt'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'abackup', 'superduper', 'reorg') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/BCWB-recheck.zip"
~~~

Copy the vanilla hardfile to an unused output path. Point the install profile there and expose the recheck ZIP as Reference:BCWB.zip with the existing Install wrapper and UnZip. Use the batch launcher or set WinUAE gfx_api_options=software for screen capture. Execute Reference:Install, answer Y, reboot to Workbench and close WinUAE. Compare the result with the ledger from the mounted build. The verification run confirmed that the final repeat ZIP and source ledger matched the mounted files by SHA-256.

~~~powershell
$installed = "$batch/installed-recheck.hdf"
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/BCWB-recheck.sources.json" --report "$batch/parity-recheck.json"
foreach ($id in 'abackup', 'superduper', 'reorg') {
    & $python tools/package.py verify $id --hardfile $installed
}
& $python tmp/baseline/update_package_coverage.py
~~~

Use separate disposable hardfiles and fresh throwaway DF1 images for the smoke tests. Run the guest setup from Workbench, open the three application icons and the ABackup preferences icon, and inspect ReOrg Help without starting an optimization. For SuperDuper check DF0 and DF1 in the control panel before starting Disk2Disk Copy. Run the RAM backup/restore and patch scripts, collect guest evidence after emulator exit, and compare the resulting HDF and ADF files. [Install profile](install.uae) [Rebuilt smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Guest scripts](smoke-media/) [Evidence extraction](collect-smoke.py) [Fixture validation source](validate-smoke.py)
