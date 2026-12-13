# Batch 21 verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The three manifests claim nine files and one drawer with zero catalogue overlaps. Five files match exact archive members by SHA-256. Four use checked BCWB inputs. All files retain protection mask 2, the TSgui drawer retains mask 0, and all comments are empty. [Archive comparison](../archive-comparison.json) [Installed inventory](../../installed-additions.json) [Package coverage](../../package-coverage.json)

| Package | Installed ownership | Source |
| --- | --- | --- |
| TSgui 2.6 beta 22 | `Programs/TSgui`, its adjacent drawer icon, and the executable, guide and respective icons inside the drawer | The publisher's 2.6b25 archive supplies the exact bilingual guide, which identifies as 2.5. The published beta 25 and older Aminet executables have different hashes from the installed beta 22 dated 14 June 2020. The checked BCWB inputs supply beta 22 and all three icons. [Installed paths](../tsgui-installed.json) |
| TransADF 4.0.46 | `C/TransADF` and `Locale/Help/english/TransADF.guide` | Both match Aminet. The stock executable is the standard build with static zlib. The archive also contains the separate Lite and RT builds. [Installed paths](../transadf-installed.json) |
| UnADF 1.2 | `C/UnADF` and `Locale/Help/english/UnADF.readme` | Both match Aminet. The command uses xfdmaster.library for optional compressed input. [Installed paths](../unadf-installed.json) |

Directory Opus's package already owns `Programs/DOpus/s/DirectoryOpus.CFG`. Its configuration points to the TSgui executable, invokes TransADF for floppy writes, and calls UnADF with `LIST` and `DEST`. Workbench's shared `def_dms.info` points to `SYS:Programs/TSgui/TSgui`. The shared `def_adf.info` points to `C:DAControl`. The xadmaster guide credits the UnADF source in its account of the built-in ADF support. A stock hardfile content scan found these references alongside the package executables and guides. [Installed content references](../installed-references.json)

The stock installer uses its standard payload copy for all nine files. It adds no package-specific startup hook or saved settings. TSgui uses the AmigaOS GUI services and trackdisk.device for standard floppies. Its optional GZIP path needs the shared GZIP command and a working pipe handler. Its optional DMS path uses the shared DMS command. The TSgui executable includes Rawread-derived code for custom ADFs. The standalone rawread command is batch 22. The shared default icons, compression tools and libraries are outside these manifest boundaries. [Installed content references](../installed-references.json) [TSgui installed inventory](../tsgui-installed.json)

## Fresh WinUAE install and reboot

The package transports verified against the manifests and each manifest verified against stock. The full local rebuild assembled 3,459 files matching the published ZIP, including 2,382 from the catalogue. The installed HDF began as a byte-identical copy of the 100 MiB vanilla reference. WinUAE mounted the rebuilt ZIP, Install wrapper and UnZip under a read-only Reference mount. The guest emitted the known missing-TZ transport warning and reached the installer's completion message. After reboot to Workbench and emulator exit, all 8,689 entries matched stock for volume label, paths, types, bytes, protection and comments. The ledger attributed all 3,813 additions and changes against vanilla. All three manifests verified again on the fresh installed HDF. The parity comparison excludes modification times. The final repeated build ZIP and source ledger matched the mounted files by SHA-256. [Installer completion](install-completion.png) [Rebooted Workbench](rebooted-workbench.png) [Full parity report](installed-parity.json) [Source ledger](media/BCWB.sources.json) [WinUAE profile](install.uae)

## Smoke checks

The A1200 68020 guests ran on separate rebuilt and stock smoke HDFs. Both used a read-only host mount, a read-only copy of batch 20's 880 KiB FFS source image in DF0, and an independent copy of its blank FFS target in DF1. Networking was disabled. The raw images, compressed image and extracted file were created in RAM. TransADF's disk write targeted only disposable DF1. The guest exported evidence to `SYS:Batch21Smoke`. The vanilla, stock and rebuilt parity disks were outside the runtime tests. [Rebuilt profile](smoke.uae) [Stock profile](stock-smoke.uae) [Guest scripts](smoke-media/)

**Workbench.** The shipped TSgui icon opened TrackSaver 2.6 beta 22 on both guests. With DF0 showing B20SRC, Disk -> File read all 80 cylinders to the default RAM path. The resulting 901,120-byte ADF matched the source SHA-256. Double-clicking the shipped guide icon opened its bilingual contents in MultiView. MultiView also opened the TransADF guide, where the Aminet readme link reported `Couldn't open TransADF.readme` on both guests. The missing target is an archive member that the stock install does not ship. [Rebuilt TSgui launch](rebuilt-tsgui-icon.png) [Stock TSgui launch](stock-tsgui-icon.png) [Rebuilt TSgui guide](rebuilt-tsgui-guide-open.png) [Stock TSgui guide](stock-tsgui-guide.png) [Rebuilt readme link](rebuilt-transadf-readme-link.png) [Stock readme link](stock-transadf-readme-link.png)

**Shell at stock protection.** The direct TSgui, TransADF and UnADF invocations displayed `file is not executable` and returned 10 on both guests. The diagnostic script enabled execute permission only on RAM copies of the same binaries. [Rebuilt Shell](rebuilt-shell-direct.png) [Stock Shell](stock-shell-direct.png) [Direct script](smoke-media/direct) [Diagnostic script](smoke-media/diagnostic)

**Disk reads and writes.** TSgui and TransADF each read DF0 to a raw RAM ADF. TransADF also made a 1,139-byte gzip image, then wrote it to DF1 with `WRITE FORMAT VERIFY`. TSgui read that target back. Each command returned 0. The four raw outputs, both DF1 host images, and the host-decompressed gzip output all matched DF0 byte-for-byte. The common image SHA-256 is `0c57f161b02ad0901bb22ed7b81d3027518308e216b5b32bc25ce2bb1f6daead`. [Rebuilt write log](rebuilt-guest-output/transadf-write.log) [Stock write log](stock-guest-output/transadf-write.log) [Validation](smoke-validation.log)

**UnADF.** Raw `LIST` correctly showed the 82-byte fixture in the 880 KiB FFS image. Raw extraction returned 0 and reported one saved file. Both extracted copies contained the exact 82 source bytes followed by 430 zero bytes. The guest listing showed 512 bytes, and the exported file retained the original protection and comment. `LIST` on the gzip image printed `ADF file is too small` and `Loading aborted` but also returned 0 on both guests. The host verified that the gzip stream expands to the exact fixture image. The cause of the compressed-input rejection is unresolved. [Rebuilt extraction](rebuilt-guest-output/unadf-extract.log) [Stock extraction](stock-guest-output/unadf-extract.log) [Rebuilt compressed input](rebuilt-guest-output/unadf-compressed.log) [Stock compressed input](stock-guest-output/unadf-compressed.log) [Issue log](../../../docs/post-migration-issues.md#disk-image-tools)

The smoke HDFs gained only the evidence drawer and its contents. The stock HDF, vanilla HDF and read-only floppy fixture matched their recorded SHA-256 values. The test covered the direct Workbench and Shell routes on a standard double-density FFS image. Directory Opus and the Workbench DMS default were mapped from installed configuration. Runtime coverage excludes those launchers, TSgui compression and custom raw-track or HDF modes, and alternate UnADF filesystems. [Rebuilt smoke diff](rebuilt-smoke-diff.json) [Stock smoke diff](stock-smoke-diff.json) [Input hashes](run-inputs.json)

## Reproduce the build

Run from the repository root in PowerShell. Put the existing Amiga LZX CLI on PATH, use the package virtual environment and 7-Zip, and choose unused output filenames.

~~~powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$cache = 'tmp/baseline/distribution-archives'
$batch = 'tmp/baseline/disk-images/rebuilt'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'tsgui', 'transadf', 'unadf') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/BCWB-recheck.zip"
~~~

Copy the vanilla HDF to an unused path. Mount that copy and expose the recheck build as `Reference:BCWB.zip` alongside the Install wrapper and UnZip. Run `Execute Reference:Install`, confirm the install, reboot to Workbench, and close WinUAE. Use the ledger from the mounted build to check parity.

~~~powershell
$installed = "$batch/installed-recheck.hdf"
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/BCWB-recheck.sources.json" --report "$batch/parity-recheck.json"
foreach ($id in 'tsgui', 'transadf', 'unadf') {
    & $python tools/package.py verify $id --hardfile $installed
}
& $python tmp/baseline/update_package_coverage.py
~~~

On separate smoke copies and fresh disposable DF1 images, launch the TSgui icon and read DF0 to its default RAM path. Run the direct Shell script and then the RAM diagnostic. Open the TSgui guide icon and follow the TransADF guide's Aminet readme link. After emulator exit, run `collect-smoke.py rebuilt`, `collect-smoke.py stock` and `validate-smoke.py rebuilt stock` with the package Python environment. [Guest scripts](smoke-media/) [Smoke runner](start-smoke.ps1) [Evidence extractor](collect-smoke.py) [Fixture validator](validate-smoke.py)
