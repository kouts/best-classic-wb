# Workbench icon libraries batch verification

Batch 7 catalogues PeterK IconLib and NewIconEmu in `b3ecd1d` on `rearchitecture/v2.1.12-baseline` after `9462507`. The manifests map three files. All keep their stock path spelling, protection mask 2 and empty comments. [IconLib catalogue](../../../../packages/iconlib.json) [NewIconEmu catalogue](../../../../packages/newicon.json) [Installed inventory](../../installed-additions.json)

## Archive and ownership evidence

| Stock path | Bytes | SHA-256 |
| --- | ---: | --- |
| `Libs/icon.library` | 35,908 | `4d420482bd0bf168fd1f299a72b1ecdc83c249551576a4021b7c9f17ef6712c8` |
| `Locale/Help/english/IconLib.guide` | 90,794 | `90334d3098676e5b4bcc066af25cea5a6ef84576f75d80c038017f49cf4fac6a` |
| `Libs/newicon.library` | 3,588 | `b432fe5a6fb288663b0dc85ddfa6c404c84121230427cca5065842bd578504bf` |

- The changelog's 46.4.582 is Peter Keunecke's release dated 20 March 2024. BCWB update `7a88004` supplied the library and guide together. The library's embedded identification is `icon.library 51.4.582 (TC020)`. The shipped guide describes TC020 as the TrueColor variant compatible with AmigaOS 3.2. The March Aminet listing records the TC020 member as `IconLib_46.4/Libs/icon.library` and the guide as `IconLib_46.4/IconLib.guide`. Their listed sizes and CRC-16 values match stock at `2c1b` and `924d`, respectively. The archive also lists a separate 68020 binary. [Archived Aminet listing](https://web.archive.org/web/20240323222904/http://aminet.net/package/util/libs/IconLib_46.4)
- The March archive download redirects to an uncaptured mirror target. The 7 May archive has TC020 build 587 even though it carries some build-582 variants. Current Aminet has TC020 build 604. Earlier local TC020 archives contain builds 555, 558 and 581. The exact build-582 archive bytes and independent member SHA-256 checks remain unresolved. The catalogue uses the checked BCWB binary and guide. [Archive comparison](../archive-comparison.json)
- `Libs/newicon.library` identifies as Stephan Rupprecht's NewIconEmu 45.0 (27 October 2000). Both the emergency boot and Workbench payload copies on the local AmigaOS 3.9 CD hardfile image match stock by SHA-256. The standalone Aminet NewIconEmu archive contains version 44.0. NewIcons 4.6 contains three different library variants and supplies no matching nonempty installed file. Version 45.0 uses the already checked BCWB source in the catalogue. [Archive comparison](../archive-comparison.json) [AmigaOS 3.9 feature list](https://os.amigaworld.de/index.php?lang=en&page=7)
- The stock installer renames the clean OS copy to `Libs/icon.library.bak`, then copies both libraries and the guide through its existing `COPY "BCWB_Files" TO SYS: ALL BUF 10`. The backup retains the clean OS library's SHA-256 and protection mask 34823. The icon.library protection command is commented out. The distribution retains the stock shared startup sequence and its general LoadModule and SetPatch logic, FBlit and Workbench startup. NewIconEmu is available to applications using the NewIcons API, including PPaint. There is no dedicated NewIcons patch command, preferences utility or startup action in the installed payload.
- The added `L:` files are GrabIFFHandler, LZX.Keyfile, PowerSnap-handler and wbstart-handler. The L drawer icon is a BCWB system icon. WBStart's handler also identifies `wbstart.library`. Those paths, the shared Libs and Help drawers, OS-supplied DefIcons command and preferences, system default icons, and application-specific icons lie outside these manifests. The tested Directory Opus, WBDock and iGame icons retain their application ownership.

## Full distribution verification

Both package transports verified against the manifests. Both manifests also verified against the reference stock and fresh rebuilt hardfiles. The rebuilt ZIP matched 3,459 published files, including 1,675 supplied through the catalogue. It is byte-identical to the Batch 6 rebuild with SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`.

WinUAE 4.10.1 booted a fresh copy of AmigaOS 3.2.2.1 and ran the stock installer from the rebuilt ZIP. The guest rebooted into BCWB Workbench, and WinUAE closed before verification. The rebuilt and stock volume labels match as `OS3.2`. The comparison matched all 8,689 entries and traced 3,813 added or changed paths. It compared path spelling, file hashes, protection bits and comments. The existing parity rule excludes timestamps. Coverage lists 20 catalogue entries, 1,675 files, 204 drawers and zero ownership overlaps. [Installer completion](install-complete.png) [Rebooted Workbench](workbench.png) [Source ledger](BestClassicWB.sources.json) [Parity report](installed-parity.json) [Coverage](../../package-coverage.json)


## Runtime smoke checks

The separate `smoke.hdf` copy booted in the A1200 profile with a 68020, no FPU and guest networking disabled. Workbench reported AmigaOS 3.2.2.1 and displayed the stock backdrop, drive icons, WBDock and BenchTrash. After boot, `Version icon.library FULL` reported 51.4 and TC020. The installed bytes carry the full 51.4.582 identification verified above. `Version newicon.library FULL` reported 45.0 and Stephan Rupprecht's emulation identification. The test-only probe opened NewIconEmu with a minimum version of 45, called `GetNewDiskObject` and `FreeNewDiskObject` on the installed Directory Opus ColorIcon, and returned 0. The probe and its scripts ran from the read-only Reference mount. [Smoke boot](smoke-workbench.png) [Versions and API result](smoke-versions-and-probe.png) [Probe generator](make-probe.py)

Workbench opened three installed drawers to exercise real icon rendering. Directory Opus displayed its BCWB ColorIcon and the Docs drawer. WBDock2 displayed the NewIcons for the guide and sample dock configurations. iGame's Icons drawer displayed the 48, 64 and 120 pixel PNG samples and the planar iGame3 sample. These checks exercised read and display on the stock Workbench screen. After closing WinUAE, the smoke copy still matched all 8,689 stock entries. [Directory Opus](smoke-dopus-icon.png) [WBDock2](smoke-wbdock-icons.png) [iGame](smoke-igame-icons.png) [Drawer script](media/icons.rexx) [Smoke parity](smoke-parity.json)

## Reproduce from the repository root

Use new output names and the repository's existing archive cache. Put the Amiga LZX CLI on PATH for the full build.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/icon-libraries'
$archives = 'tmp/baseline/distribution-archives'
foreach ($package in @('iconlib', 'newicon')) {
    & $python tools/package.py build $package --archives $archives --output "$batch/$package-recheck.hdf"
    & $python tools/package.py verify $package --hardfile "$batch/$package-recheck.hdf"
    & $python tools/package.py verify $package --hardfile tmp/baseline/BCWB-v2.1.12-installed.hdf
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $archives --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Boot a fresh vanilla hardfile using the install profile with the rebuilt ZIP mounted as `Reference:BCWB.zip`. In Workbench, run `Execute Reference:Install`, confirm the installer, wait for completion, and reboot. Close WinUAE after Workbench appears. Boot a separate copy of the verified hardfile with the smoke profile. Run `Execute Reference:Smoke` to verify both libraries and exercise the compatibility API. Run `Execute Reference:Drawers` to open the three drawers in turn. [Install profile](install.uae) [Guest install script](media/Install) [Smoke profile](smoke.uae) [Guest smoke script](media/Smoke) [Run inputs](run-inputs.json)

```powershell
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/distribution.py verify-install --clean $clean --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB.sources.json" --report "$batch/rebuilt/installed-parity.json"
& $python tools/package.py verify iconlib --hardfile "$batch/rebuilt/installed.hdf"
& $python tools/package.py verify newicon --hardfile "$batch/rebuilt/installed.hdf"
& $python tmp/baseline/update_package_coverage.py
```
