# WBDock batch verification

Batch 6 catalogues WBDock 2.907 in local commit `9462507` on `rearchitecture/v2.1.12-baseline`, based on `6a230be`. The manifest owns the complete `Expansion/WBDock2` drawer and sibling icon, plus `WBStartup/WBDock` and `WBStartup/WBDock.info`. It maps 65 files and 19 drawers. Files retain protection mask 2, drawers retain mask 0, and comments are empty. [Catalogue](../../../../packages/wbdock.json) [Installed inventory](../../installed-additions.json)

## Source and startup evidence

- The executable at `Expansion/WBDock2/WBDock` and the copy at `WBStartup/WBDock` both identify as WBDock 2.907 (25 July 2023). Both 132,924-byte files match `WBDock2/WBDock` in Thomas Rapp's archive, SHA-256 `28debd5edadd13a6ee892c6af54b5e1c602b2e27ccf99afa24364351e0b6195f`. The archive SHA-256 is `c2f894e39f677e1e658b8c626e634c7335bf90662114dca18dc48856708c238a`. [Publisher page](https://thomas-rapp.hier-im-netz.de/amiga/wbdock.html) [Pinned archive](https://thomas-rapp.hier-im-netz.de/amiga/wbdock2.lha)
- The archive supplies 54 stock paths, including the two executables, guide, dock apps and switchwin icon, four compiled catalogs, brushes, fonts, presets, graphics, SDK, translations and `wbex`. The actual Latin-1 French and Turkish member names are recorded in the manifest. Windows `tar.exe` 3.8.9 rejected this LhA, so the build uses 7-Zip and accounts for its OEM filename decoding. Installed paths preserve the bytes from the stock UnZip workflow, including `franÃ§ais` and `tÃ¼rkÃ§e`. [Archive comparison](../archive-comparison.json) [Upstream check](../update-report.json)
- Eleven stock files keep their checked BCWB sources. They are the active `WBDock.config`, its `Patterns/simple.iff` background and nine differing icons. The supplied `FUNNYDOCK`, `LCARS` and `SPELLARIUM` sample lists match upstream. The startup icon includes `DONOTWAIT`, `CONFIG=SYS:Expansion/WBDock2/wbdock.config` and `PATTERN=Patterns/simple.iff`. The Expansion executable has its own checked icon with `CONFIG=wbdock.config`.
- The stock installer copies the tree with `COPY "BCWB_Files" TO SYS: ALL BUF 10`. WBDock starts through `WBStartup` when `S:Startup-sequence` runs `LoadWB`. The installer and startup scripts have no WBDock-specific copy, protection, assign or run command.
- The second line of the stock dock list targets `SYS:Programs/DOpus/DirectoryOpus` and uses the application's own icon. The Directory Opus catalogue continues to own the executable, the icon and `Programs/DOpus/s/DirectoryOpus.CFG`. The 30,760-byte configuration matches the checked BCWB file, SHA-256 `78be553829d4bca1717bd2973bd39a9572e7a17226bcbacf1870d4a68bfb8376`. [Directory Opus catalogue](../../../../packages/directory-opus.json)

## Build and WinUAE parity

The WBDock manifest verified on the package transport, the stock hardfile and the freshly installed hardfile. The full ZIP matched all 3,459 shipped files, including 1,672 supplied through the catalogue. It was byte-identical to the previous local rebuild, SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`.

WinUAE 4.10.1 booted a fresh copy of the vanilla AmigaOS 3.2.2.1 hardfile and ran the stock BCWB installer from the rebuilt ZIP. The guest rebooted into BCWB Workbench before WinUAE closed. The comparison matched the stock volume label and all 8,689 paths, file hashes, protection bits and comments. The report traced 3,813 added or changed entries. The established parity rule excludes modification times. The independent Directory Opus manifest also verified all 74 files and 15 drawers in the fresh install. Coverage lists 18 catalogue entries, 1,672 files, 204 drawers and zero ownership overlaps. [Installer completion](install-complete.png) [Rebooted Workbench](workbench.png) [Source ledger](BestClassicWB.sources.json) [Parity report](installed-parity.json) [Run inputs](run-inputs.json) [Coverage](../../package-coverage.json)

## Runtime smoke checks

The disposable rebuilt smoke copy booted the A1200 profile with a 68020, no FPU and guest networking disabled. WBDock started automatically and its title identified 2.907 for 68K. The pointer highlighted the second dock item and WBDock displayed the `DirectoryOpus` tooltip. Clicking selected the item, but Workbench stayed visible and no `DOPUS.1` port appeared. WBDock's ARexx `GETPOS` returned the bounds of the selected second item. The unmodified stock control reproduced the same result. [Rebuilt boot](smoke-dock-startup.png) [Selected item](smoke-directory-opus-select.png) [Rebuilt port probe](smoke-directory-opus-dock-probe.png) [Stock selection](stock-smoke-dock-select.png) [Stock result](stock-smoke-after-dock-click.png)

On the unmodified rebuilt smoke copy, `C:WBLoad SYS:Programs/DOpus/DirectoryOpus` opened Directory Opus 4.16 with the expected two-pane BCWB layout and the `ClearRAM`, `ADF->HD` and `Disk Arc` buttons. The stock target has protection mask 2, which clears execute permission. Applying `Protect SYS:Programs/DOpus/DirectoryOpus +e` on the disposable stock control changed the mask to 0. Clicking the same dock item then opened the same configured Directory Opus interface. [Rebuilt WBLoad control](smoke-directory-opus-wbload.png) [Stock protection test](stock-smoke-dock-probe-and-protection.png) [Stock dock launch with execute permission](stock-diagnostic-dock-launch.png)

An additional copy of the rebuilt image changed the same Amiga protection mask from 2 to 0. A full comparison before boot confirmed that one protection bit was the only installed-entry difference. Clicking the actual second WBDock item then opened `DOPUS.1` and showed the BCWB button bank and `SYS:` and `Ram:` panes. The verified installed image and original rebuilt smoke copy retain the stock mask and configuration. [Rebuilt diagnostic selection](rebuilt-diagnostic-dock-select.png) [Rebuilt dock launch with the BCWB layout](rebuilt-diagnostic-dock-launch.png) [Diagnostic profile](dock-enabled-smoke.uae)

## Reproduce from the repository root

Use fresh output names and put Amiga LZX CLI on PATH for the full build.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/wbdock'
$archives = 'tmp/baseline/distribution-archives'
& $python tools/update_report.py fetch-pinned --archives $archives
& $python tools/package.py build wbdock --archives $archives --output "$batch/wbdock-recheck.hdf"
& $python tools/package.py verify wbdock --hardfile "$batch/wbdock-recheck.hdf"
& $python tools/package.py verify wbdock --hardfile tmp/baseline/BCWB-v2.1.12-installed.hdf
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $archives --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Boot a fresh vanilla hardfile copy using [the install profile](install.uae). Mount the rebuilt ZIP as `Reference:BCWB.zip` with [the guest install script](media/Install) and [the guest UnZip tool](media/UnZip) on the read-only host mount. Use Workbench's Execute dialog to run `Execute Reference:Install`, confirm installation, reboot to Workbench and close WinUAE. Use [the smoke profile](smoke.uae) with a copy of the verified hardfile. Click the second WBDock item. Use [the ARexx probe](media/dockprobe.rexx) to report the ports and the last selected item.

```powershell
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/distribution.py verify-install --clean $clean --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB.sources.json" --report "$batch/rebuilt/installed-parity.json"
& $python tools/package.py verify wbdock --hardfile "$batch/rebuilt/installed.hdf"
& $python tools/package.py verify directory-opus --hardfile "$batch/rebuilt/installed.hdf"
& $python tools/update_report.py report --output "$batch/update-report.json"
& $python tmp/baseline/update_package_coverage.py
```
