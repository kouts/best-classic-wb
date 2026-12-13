# Audio playback and libraries batch verification

Committed locally as `432830e` on `rearchitecture/v2.1.12-baseline`. The queue, handoff, package register, coverage and evidence remain local under the existing ignored `tmp` tree. The next ready batch is playsid, ACDPlay and DTView2.

SongPlayer 1.62 maps 117 stock files and 32 drawers: 105 files match the pinned `SongPlayer.lha`; the BCWB payload supplies `SongPlayer.cfg` and 11 icons. The installed accented names, protection masks and comments are recorded in the manifest. [SongPlayer evidence](../songplayer-evidence.json)

INOVAMusic 3.1 (8 June 1993) has one independently owned library. Its exact upstream archive is unresolved; the manifest retains the stock-matching tracked BCWB source with SHA-256. Directory Opus references this library. The checked DOpus, DeliTracker and EaglePlayer archives did not supply it; Aminet searches for `inova` and `musiclib` did not identify an archive. [INOVAMusic evidence](../inovamusic-evidence.json)

The installed `Libs/mpega.library` is the standalone 2.4 68020/30 integer build, renamed from `mpega_library/libs/mpega020.library`. Its 87,680 bytes match EaglePlayer's `Libs/68020/mpega.library` and stock, SHA-256 `a0e82ba6347809139067a6be0d88ddcdbe3ffcb0e09a225a87792a4744d21a12`. The independent `mpega` manifest owns this path. Neither the published payload nor the installed inventory contains `C/mpega`; `MPEGA35.lha` was inspected as a separate command archive and is not part of this install. [Shared library comparison](../mpega-shared-library.json)

All three transport hardfiles built and passed `tools/package.py verify` against both the transport and the stock hardfile. The full distribution rebuild checked all 3,459 files against the published ZIP and used 976 catalogue files. Its ZIP SHA-256 remains `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. Both newly pinned upstream URLs returned the recorded archive hashes. INOVAMusic has no verified upstream URL. [Upstream check](../update-report.json)

The published stock installer ran inside WinUAE 4.10.1 on a fresh copy of the original AmigaOS 3.2.2.1 hardfile (clean SHA-256 `1c468e3b20aaf8375694463a07d9ff4934cba2d92ab70c322059a9b828a10a9f`). It completed, then rebooted to the BCWB Workbench. WinUAE exited through `IPC_QUIT` before disk verification. The comparison passed across all 8,689 installed entries and traced 3,813 added or changed paths, with no added, removed or changed entries relative to stock. Each new package also passed individual verification against this fresh installed disk. Modification times remain excluded under the established parity rules. [Install completion](install-complete.png) [Workbench](workbench.png) [Parity report](installed-parity.json) [Source ledger](BestClassicWB.sources.json) [Run inputs](run-inputs.json)

On the separate smoke disk, `Version inovamusic.library` loaded and reported 3.1, `Version mpega.library` loaded and reported 2.4, and the SongPlayer executable reported 1.62. [Library load results](library-results.png)

SongPlayer 1.62 opened successfully through `WBLoad SYS:Programs/SongPlayer/SongPlayer` with its shipped configuration and graphical controls. Audio playback was not exercised. [SongPlayer launch](songplayer-workbench.png)

The shipped protection mask is preserved. Shell `Run` does not provide a useful graphical launch for these stock files, and the shipped `WBRun` wrapper itself reports that it is not executable. Runtime application launch uses the AmigaOS `WBLoad` command, as in the previous audio-player batch. No protection bits were changed for the smoke checks.

The desktop computer-use helper timed out on both capture attempts. Guest commands and screenshots used WinUAE's existing local named-pipe interface instead. Screenshots came from WinUAE's native `AKS_SCREENSHOT_FILE` event. `install.uae` targets the parity disk; `smoke.uae` targets a separate copy. The `media` directory contains the rebuilt ZIP, existing UnZip tool, stock install launcher, and runtime probe scripts. Nothing was published or pushed.

## Reproduce from the repository root

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
& $python tools/update_report.py fetch-pinned --archives tmp/baseline/distribution-archives
# Choose fresh output names if these already exist.
& $python tools/package.py build songplayer --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-playback/songplayer.hdf
& $python tools/package.py build inovamusic --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-playback/inovamusic.hdf
& $python tools/package.py build mpega --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-playback/mpega.hdf
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives tmp/baseline/distribution-archives --output tmp/baseline/audio-playback/rebuilt/BestClassicWB.zip
& $python tools/distribution.py verify-install --clean 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf' --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed tmp/baseline/audio-playback/rebuilt/installed.hdf --ledger tmp/baseline/audio-playback/rebuilt/BestClassicWB.sources.json --report tmp/baseline/audio-playback/rebuilt/installed-parity.json
& $python tools/package.py verify songplayer --hardfile tmp/baseline/audio-playback/rebuilt/installed.hdf
& $python tools/package.py verify inovamusic --hardfile tmp/baseline/audio-playback/rebuilt/installed.hdf
& $python tools/package.py verify mpega --hardfile tmp/baseline/audio-playback/rebuilt/installed.hdf
& $python tmp/baseline/update_package_coverage.py
```
