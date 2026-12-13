# Audio and media utilities batch verification

Batch 3 migrated `playsid`, ACDPlay and DTView2 in local commit `ab8670e` on `rearchitecture/v2.1.12-baseline`, based on `432830e`. Evidence, archives, hardfiles and migration records remain in the existing ignored `tmp` tree. No push or release is part of this batch.

The independent `playsid` manifest owns only `Libs/playsid.library`. The stock 27,992-byte library identifies version 1.1 (19.06.94), SHA-256 `0789be34be4ea11f9833da67239e8d380080042c32673f4da3551ca37553a042`. It matches `PlaySID3.0/libs/playsid.library` in the already-pinned `DeliTracker_II/Bonus/playsid3.lha`, nested SHA-256 `fdcae4c39300e0bcc6d6afea59b62d376d95158deef0933d3efd9c03635d017f`. The separately inspected Aminet `PlaySID3.lha` has different archive bytes but the same library. DeliTracker continues to own its matching PlaySID document and BCWB replacement document icon. Its DeliSID player references the shared library. The installed inventory, all adjacent `L` files, archive installer and payload references show no installed PlaySID application, handler, library icon, prefs or startup files. EaglePlayer retains its own PlaySid plugin. [Input hashes](../source-inputs.json) [Archive members and stock matches](../archive-comparison.json) [Adjacent files and references](../adjacent-files.json)

ACDPlay's executable identifies 1.6 [000] (23.07.98) and matches `acdplay/acdplay/ACDPlay` in [ACDPlay_16.lha](https://aminet.net/disk/cdrom/ACDPlay_16.lha), archive SHA-256 `bd80973b274360700b5f8f1b0979f5831caacd71989df900ca5f8e2a08d0bc01`. The other package file is BCWB's replacement icon; it preserves `DEVICE=scsi.device`, `UNIT=1`, `AUTOSTART=NO`, `DISKPATH=PROGDIR:Disks` and literal `CX_POPOKEY`. Stock has no ACDPlay guide, catalogs, ARexx scripts, Disks drawer or `acdplay.cfg`. These upstream extras are not newly installed. The 1.6 guide says internal SCSI routines replaced cdplay.library, despite stale manual-install instructions in the same guide; stock has no cdplay.library. Optional screennotify remains separately owned. [ACDPlay evidence](../acdplay-evidence.json)

DTView2 identifies V1.5b in the executable and 1.5b in its English document. Its executable, icon and relocated `Locale/Help/english/DTView2.doc` retain checked BCWB inputs. The icon's `DEFAULTDIR=sys:` is preserved. The current [DTView2.lha](https://aminet.net/gfx/show/DTView2.lha), SHA-256 `f8d48f0a35a55fa7b148ed379d44ef0b06e09eff02bcb98ebf346bd9a4eb122b`, contains 1.7 and no member matching these three stock files. Aminet's current readme and the FAU mirror both report 1.7, replacing 1.5c; the former lowercase archive/readme URLs return 404. Searches for 1.5b/1.5 did not locate an exact archive. The exact upstream 1.5b source remains unresolved. No `dtview2.txt`, additional viewer, catalogs or extra icons are installed. Shared help drawers are not owned by this package. [DTView2 evidence](../dtview2-evidence.json) [URL checks](../dtview2-url-checks.json)

All six files retain stock protection mask 2 and empty comments. No package owns an existing shared system drawer. All three transport hardfiles built successfully and passed manifest verification against both transport and stock. The full distribution rebuild verified all 3,459 shipped files, including 982 catalogue files, against the published ZIP. Rebuilt ZIP SHA-256 is `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The upstream check returned unchanged bytes at both pinned batch URLs. DTView2 has no verified 1.5b upstream URL. [Upstream check](../update-report.json) [Source ledger](BestClassicWB.sources.json)

The published stock installer ran in isolated WinUAE 4.10.1 on a fresh copy of the original AmigaOS 3.2.2.1 hardfile, completed, and rebooted to BCWB Workbench. WinUAE exited via `IPC_QUIT` before verification. Installed parity passed across all 8,689 stock entries, with 3,813 added or changed paths traced and zero extra, missing or changed entries relative to stock. Individual verification of all three packages also passed against this fresh disk. Modification times remain excluded under the established parity rules. [Install completion](install-complete.png) [Workbench](workbench.png) [Parity report](installed-parity.json) [Run inputs](run-inputs.json)

On the separate `smoke.hdf`, `Version playsid.library` loaded and reported 1.1; a file probe also reported 1.1. ACDPlay's executable probe reported 1.6 [000]. [Version results](library-results.png)

DTView2 opened through WBLoad, displayed its copyright requester, then its stock `DEFAULTDIR=sys:` file requester. After acknowledging the requester, it decoded and displayed the unmodified stock `Expansion/WBDock2/dockbrush/wood60.iff`, supplied through the read-only Reference host mount as `p`. The screen title identified V1.5b. The initial `Palette.ilbm` sample was a palette-only FORM with no BODY chunk; the actual display check used the complete 2,008-byte wood image. [DTView2 image display](dtview2-image-result.png)

ACDPlay opened through `WBLoad SYS:Utilities/ACDPlay` and read the shipped icon. It displayed `Could not open SCSI device 'scsi.device' Unit 1 LUN 0`, consistent with the preserved unit 1 tooltype and this profile's lack of an exposed CD-ROM device. The same launch on a separate stock-installed copy produced the identical message. No CD-ROM playback was exercised. [Stock startup message](acdplay-stock-startup.png) [Rebuilt startup message](acdplay-startup.png)

No protection bits were changed for these probes. SID/audio CD playback was not exercised. The AmigaOS WBLoad help documents Workbench startup and `&` for asynchronous use. The DTView2 check used its file requester rather than relying on CLI argument handling.

Guest commands and captures used WinUAE's existing local named-pipe API and native `AKS_SCREENSHOT_FILE` event. The desktop helper inventory did not expose the hidden emulator window. The input helper waits for the Execute dialog to paint; splitting dialog opening and text entry allows visual readiness checks. Guest scripts must use LF line endings: the initial CRLF harness made trailing CR characters invalidate probe arguments; the reported results use the corrected LF scripts. `install.uae` targets the verified parity image; `smoke.uae` and `stock-smoke.uae` target separate copies. The media directory retains the rebuilt ZIP, existing UnZip, stock launcher and probes. Nothing was published or pushed.

## Reproduce from the repository root

Use new output names if the listed outputs already exist.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
& $python tools/update_report.py fetch-pinned --archives tmp/baseline/distribution-archives
& $python tools/package.py build playsid --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-media/playsid.hdf
& $python tools/package.py build acdplay --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-media/acdplay.hdf
& $python tools/package.py build dtview2 --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-media/dtview2.hdf
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-media/rebuilt/BestClassicWB.zip
& $python tools/distribution.py verify-install --clean 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf' --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed tmp/baseline/audio-media/rebuilt/installed.hdf --ledger tmp/baseline/audio-media/rebuilt/BestClassicWB.sources.json --report tmp/baseline/audio-media/rebuilt/installed-parity.json
& $python tools/package.py verify playsid --hardfile tmp/baseline/audio-media/rebuilt/installed.hdf
& $python tools/package.py verify acdplay --hardfile tmp/baseline/audio-media/rebuilt/installed.hdf
& $python tools/package.py verify dtview2 --hardfile tmp/baseline/audio-media/rebuilt/installed.hdf
& $python tools/update_report.py report --output tmp/baseline/audio-media/update-report.json
& $python tmp/baseline/update_package_coverage.py
```
