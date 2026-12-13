# Shell and terminal verification

Batch 9 groups ViNCEd 3.107 and its SetVNC 41.50 preferences editor in one package in `942517b`. The catalogue maps 13 stock files. Each has Amiga protection mask 2 and an empty comment. Six mappings come from two pinned Aminet releases and seven from checked BCWB inputs. The package builder verified every mapping on the transport, stock reference and fresh rebuilt installation. [Manifest](../../../../packages/vinced.json) [Installed inventory](../../installed-additions.json)

## Archive comparison

| Release checked | ViNCEd library | SetVNC after decoding | Result |
| --- | --- | --- | --- |
| 3.95.1 | 3.95 | 41.50, 12 June 2020 | SetVNC matches stock by SHA-256. |
| 3.106.1 | 3.106 | 41.51, 17 January 2024 | The older library and guide differ from stock. |
| 3.107 | 3.107, 27 March 2024 | 41.51, 17 January 2024 | The library, English guide and all three mount files match stock. |
| 3.108 | 3.108 | 41.51, 17 January 2024 | The library differs. The guide still reports 41.40 but its bytes differ. |
| 3.110 | 3.110 | 41.51, 17 January 2024 | The current Aminet and FAU mirror archives match each other. Their library and guide differ from stock. |

The 3.107 archive was recovered from the 9 May 2024 snapshot of the Aminet Singapore mirror. Its library identifies as ViNCEd 3.107 and its guide identifies as 41.40 (1 April 2024). BCWB commit `8cb5779` updated both inputs and retained the earlier SetVNC executable. The 3.95.1 archive provides `C/SetVNC.coded`. Its `Extras/Decode` is identical to the decoder in the 3.107 archive. Running the publisher decoder on the 3.107 test input in WinUAE returned 0. Its exported 41.51 binary matched the builder's decoding by SHA-256. Applying the same transform to the 3.95.1 member produces the installed SetVNC 41.50 SHA-256 `30b381e58e4c62b4886046f2c976d38bdb50a9000b68bba5f18a830e81dce8d2`. The distribution ledger records the original member and transform. [Archive and member SHA-256 comparison](../archive-comparison.json) [3.107 archive](https://web.archive.org/web/20240509064829id_/http://sg.aminet.net/util/shell/ViNCEd.lha) [3.95.1 archive](https://web.archive.org/web/20200916174900id_/https://aminet.net/util/shell/ViNCEd.lha) [Publisher decoder check](smoke-decode.png)

The active 6,575-byte `ViNCEd.prefs` starts with a 3.91 export header dated 22 December 2001. The checked Aminet profiles and local OS 3.9 CD preferences differ by SHA-256. The CD's emergency and Workbench payloads contain ViNCEd 3.79 and SetVNC 41.45. The checked BCWB files supply the active preferences, the guide path and the five package icons. The archive also contains an optional `topaz6` font whose two files match the installed font. The font remains in queue batch 17. [Archive comparison](../archive-comparison.json)

## Stock startup and ownership

- BCWB copies the archive payload into `SYS:` with the stock installer. The installer backs up the target startup files and uses its shared startup sequence on the next boot. It does not run the publisher's ViNCEd installer or enable execute permission on SetVNC.
- Startup exposes `ENVARC:` through `ENV:` and mounts `DEVS:DOSDrivers/~(#?.info)`. The 42.70 mount files point to `LIBS:vnc.library` with a 4,096-byte stack. VNC and NEWCON start in cooked mode and VNR starts in raw mode. The global startup keeps the native CON handler and still runs ConClip.
- `System/Shell_VNC.info` uses the OS `System/CLI` with `VNC:20/100/600/240/AmigaShell/SHELL/CLOSE`. The standard `System/Shell.info` uses `CON:0///130/AmigaShell/CLOSE/ICONIFY` and remains with the system payload. `System/CLI` and `S/Shell-startup` match vanilla.
- `Prefs/SetVNC.info` targets `C:SetVNC` and has its own VNC window tooltype, `ACTION=load global modify prefs` and `HELPPATH=HELP:english/ViNCEd.guide`. The checked `ENVARC:VNCGuide.Path` names the same installed English guide. The package leaves shared system drawers with their existing ownership. The upstream job-control scripts, locale catalogues, NamedConsoleHandler and boot shim are outside the installed batch. [BCWB installer](../../../../src/BestClassicWB/BCWB) [Shared startup](../../../../src/BestClassicWB/BCWB_Files/S/Startup-sequence)

## Full distribution

The final build verified 3,459 published ZIP files and their layout and ZIP attributes. The catalogue supplied 1,704 files. The final ZIP SHA-256 is `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`, identical to the ZIP mounted at `Reference:BCWB.zip`. The final ledger traces SetVNC to the pinned 3.95.1 member.

WinUAE 4.10.1 booted a SHA-256-checked copy of the vanilla AmigaOS 3.2.2.1 hardfile. The guest ran `Execute Reference:Install` and the stock installer completed. After a soft reset to Workbench, WinUAE closed to flush the disk. The comparison with stock found no added, removed or changed paths across 8,689 entries and matched the `OS3.2` label. It traced 3,813 added or changed paths relative to vanilla using the final source ledger. The comparison covers literal paths, content, protection and comments. The existing parity comparison excludes modification timestamps. [Completion](installer-finished.png) [Rebooted Workbench](rebooted-workbench.png) [Final source ledger](final-build/BestClassicWB-final.sources.json) [Final parity report](final-install-parity.json)

## Runtime

The rebuilt smoke, stock control and diagnostic images use the A1200 68020 NoFPU profile with guest networking disabled. The standard Workbench Shell project opened the native CON window and ran an Echo command. Both the rebuilt and stock Shell_VNC project icons opened the ViNCEd console with its Help and Settings buttons. The startup banner reported ViNCEd 3.107. The running library reported `vnc.library 42.107` and the disk file reported `ViNCEd 3.107`. The guest verified SetVNC 41.50 and guide 41.40 from their installed files, found the 6,575-byte `ENV:ViNCEd.prefs` and read `HELP:english/ViNCEd.guide` from `ENV:VNCGuide.Path`. [Native Shell](smoke-native-command.png) [ViNCEd project](smoke-vinced-open.png) [Rebuilt console tests](smoke-runtime.png) [Stock console tests](stock-runtime-confirmed.png)

With the stock protection mask, the SetVNC preferences project did not display an editor on either copy. `C:SetVNC` reported `Unknown data type for setvnc`. `C:SetVNC Help` reported `wrong number of arguments` and returned 20. The stock control remained at full parity. [Rebuilt preferences attempt](smoke-prefs-after-open.png) [Stock preferences attempt](stock-setvnc-icon.png) [Stock control parity](stock-smoke-parity.json)

A third disposable hardfile enabled execution on `C/SetVNC`. Calling `C:SetVNC Help` from ViNCEd opened the installed English guide in MultiView. The background test script reported return 20 after the viewer closed. A separate Workbench open of the installed preferences project displayed the ViNCEd Preferences editor. The diagnostic disk comparison found only the SetVNC protection change from 2 to 0. The verified install keeps the stock mask. Runtime scope covered the standard and VNC Shells, guide display and opening the global preferences editor for inspection. VNR raw input, NEWCON, job control, the CON override and saving preferences were outside this smoke run. [Guide launched through SetVNC](diagnostic-guide-check.png) [Preferences project on the diagnostic copy](diagnostic-project.png) [Diagnostic disk comparison](diagnostic-diff.json)

## Reproduce from the checkout

Use the shared archive cache, the repository Python environment and the existing Amiga LZX CLI on PATH. Use unused names for build artifacts.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/shell-terminal'
$archives = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $archives
& $python tools/package.py build vinced --archives $archives --output "$batch/vinced-recheck.hdf"
& $python tools/package.py verify vinced --hardfile "$batch/vinced-recheck.hdf"
& $python tools/package.py verify vinced --hardfile $stock
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $archives --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Point the install profile at a fresh vanilla copy and expose the rebuilt ZIP as `Reference:BCWB.zip` on the read-only media. Run `Execute Reference:Install`, answer Y and reset after completion. Wait for Workbench and close WinUAE. For runtime checks, boot the separate smoke profiles, open the standard Shell or Shell_VNC project, and run `Execute Reference:Smoke` in ViNCEd. The Workbench scripts issue the normal icon-open command. The Windows IPC helper uses WinUAE's own keyboard events and screenshots when desktop window capture times out. [Install profile](install.uae) [Guest installer](media/Install) [Rebuilt smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Diagnostic profile](diagnostic.uae) [Icon launcher](media/Launch.rexx) [Guest checks](media/Smoke) [WinUAE IPC helper](winuae-ipc.ps1)

```powershell
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB-recheck.sources.json" --report "$batch/rebuilt/parity-recheck.json"
& $python tools/package.py verify vinced --hardfile "$batch/rebuilt/installed.hdf"
& $python tmp/baseline/update_package_coverage.py
```

[Run inputs](run-inputs.json) [Coverage](../../package-coverage.json)
