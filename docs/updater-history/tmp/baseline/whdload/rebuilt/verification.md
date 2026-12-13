# WHDLoad batch verification

Batch 5 adds WHDLoad and WHDLoadCD32 18.9 in local commit `6a230be` on `rearchitecture/v2.1.12-baseline`, based on `4cb91ed`. The two manifests map 233 files and 11 drawers. Files retain protection mask 2 and drawers retain mask 0. All comments are empty.

## Archive and ownership evidence

| Stock executable | Embedded build | Size | SHA-256 |
| --- | --- | ---: | --- |
| `C/WHDLoad` and `Expansion/WHDLoad/C/WHDLoad` | 18.9 build 6601 (1 May 2023) | 151,390 | `852657ff1304ee3ce5cc0f98e9fd259945af6a1d021b89cc524e92ad370bafac` |
| `C/WHDLoadCD32` and `Expansion/WHDLoad/C/WHDLoadCD32` | 18.9 build 6602 (1 May 2023) | 42,638 | `3a7a0340b94ee1d27a654c734086a312e5c4f03d66a7c41ce20cdf60497f564a` |

The publisher's user and developer archives both match 225 stock paths by SHA-256 at the expected archive member names. Each loader's copies match `WHDLoad/C/<name>`. DIC 1.3, RawDIC 6.1 build 172 and Patcher 1.06 also match both upstream archives in `C:` and in the Expansion copy. These are disk imaging and installer utilities distributed with WHDLoad. Each manifest pins the smaller user archive, SHA-256 `5ae7830bc466c3540558fce6fff0d4613cdc4f146326e18bf27c5bdd94372344`. The independently checked developer archive has SHA-256 `17f529cbda285e1f6af439ffe9d3787de04d73cd0445301dfd1311d3416654ce`. [User archive](https://whdload.de/whdload/old-whdload/WHDLoad_18.9_usr.lzx) [Developer archive](https://whdload.de/whdload/old-whdload/WHDLoad_18.9_dev.lzx) [Path-by-path comparison](../archive-comparison.json)

The `whdload` manifest owns 232 files and 11 drawers. It includes the complete `Expansion/WHDLoad` tree and sibling icon, the standard loader and three helper commands in `C:`, the three files in `S:`, and the BCWB `Devs/Kickstarts.info` drawer icon. Keeping the complete Expansion drawer under one manifest lets the package verifier check all its descendants. The `whdloadcd32` manifest owns the executable at `C/WHDLoadCD32`. The upstream documentation targets a plain CD32 for that variant. The installed BCWB icon is a placeholder. The inventory has no `Devs/Kickstarts` drawer, ROM images or relocation tables, WHDLoad key or VFS module, or bundled game slaves. The upstream Install script and additional documentation language drawers are absent from the installed BCWB package. [CD32 documentation](https://whdload.de/docs/en/cd32.html)

The three `Expansion/WHDLoad/S` files are upstream examples. The three live-location `S:` files retain BCWB bytes. The preferences use commented `Execute S:...` examples and omit the upstream `NoWriteInfo` example. Startup and cleanup omit the upstream `ExecuteArgs` example headers and preserve the conditional smbfs pause and resume logic. Stock leaves those hooks commented out. The upstream option table lists both hooks for the standard build. Four Expansion drawer icons also retain their BCWB bytes. The other documentation icons match upstream. [18.9 source comparison](../archive-comparison.json)

The stock BCWB installer copies these paths with its existing `COPY "BCWB_Files" TO SYS: ALL BUF 10` action. There is no WHDLoad-specific BCWB installer command, protection override, startup assign, or execution in the system startup scripts. The WHDLoad user archive's own installer can copy the commands and populate `S:`, but the stock BCWB install only uses the payload copy. iGame stays in its own package and uses Workbench launching for game icons whose default tool can select WHDLoad. [iGame source](https://github.com/MrZammler/iGame/blob/v2.4.6/src/funcs.c)

## Build and WinUAE parity

The Windows catalogue uses Amiga LZX CLI v0.1.5 (`lzx.exe` on PATH). The builder checks the archive SHA-256 before extraction and each selected file SHA-256 after extraction. The upstream report independently fetched and matched the pinned archive. Both manifests verified against their own transport hardfiles, the stock-installed hardfile and the fresh distribution install. [LZX CLI release](https://github.com/bitplane/amiga-lzx/releases/tag/v0.1.5) [Upstream check](../update-report.json)

The rebuilt distribution matched all 3,459 shipped files, including 1,607 from the catalogue. It was byte-identical to the previous local rebuild, SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. Isolated WinUAE 4.10.1 ran the stock installer against a fresh AmigaOS 3.2.2.1 copy using that ZIP. After WinUAE closed, the verifier matched the stock volume label and all 8,689 paths, file hashes, protection bits and comments. It traced 3,813 added or changed paths with zero missing, extra, changed or unattributed entries. The established comparison excludes modification times. Coverage maps 1,607 files and 185 drawers across 17 manifests with zero overlaps. [Installer completion](install-complete.png) [Workbench](workbench.png) [Run inputs](run-inputs.json) [Parity report](installed-parity.json) [Source ledger](BestClassicWB-final.sources.json) [Coverage](../../package-coverage.json)

## Runtime smoke checks

A disposable copy booted a 68020 no-FPU A1200 profile with guest networking disabled. AmigaDOS `Version ... FILE FULL` reported WHDLoad 18.9 build 6601 and WHDLoadCD32 18.9 build 6602 for both their `C:` and Expansion paths. The CD32 smoke check was limited to file versions. [Version results](version-results-clean.png) [Guest version log](smoke-versions.txt) [Smoke profile](smoke.uae) [Guest probe](media/probe)

The Shell refused to execute `C:WHDLoad` directly with stock protection mask 2, which sets the AmigaDOS no-execute bit. A Workbench launch through `C:WBLoad` used the local 1943 v1.4 fixture and reached the game's title screen under build 6601 with the original protection bits. The fixture was copied to RAM for the run. The guest returned to Workbench using the slave's raw quit key `$5d`. The run covered launch, title display and exit. [Shell result](1943-launch.png) [WHDLoad splash](1943-workbench-launch.png) [Game title](1943-title.png) [Return to Workbench](1943-return.png) [Guest launch script](media/wbplay)

## Reproduce from the repository root

Use fresh output filenames. Put Amiga LZX CLI v0.1.5 on PATH before building.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/whdload'
$archives = 'tmp/baseline/distribution-archives'
& $python tools/update_report.py fetch-pinned --archives $archives
foreach ($id in 'whdload', 'whdloadcd32') {
    & $python tools/package.py build $id --archives $archives --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
}
& $python tools/distribution.py build --stock-zip 'tmp/baseline/BestClassicWB-v2.1.12.zip' --archives $archives --output "$batch/rebuilt/BestClassicWB-recheck.zip"
```

Mount the rebuilt ZIP as `Reference:BCWB.zip` using the read-only host mount in [the install profile](install.uae). Boot WinUAE against a fresh vanilla hardfile copy and run `Execute Reference:Install` via the Workbench Execute dialog. Confirm the installation, reboot to Workbench and close WinUAE to flush the disk. Run version and gameplay probes from [the separate smoke profile](smoke.uae) against a copy of the verified disk.

```powershell
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/distribution.py verify-install --clean $clean --stock 'tmp/baseline/BCWB-v2.1.12-installed.hdf' --installed "$batch/rebuilt/installed.hdf" --ledger "$batch/rebuilt/BestClassicWB-final.sources.json" --report "$batch/rebuilt/installed-parity.json"
foreach ($id in 'whdload', 'whdloadcd32') {
    & $python tools/package.py verify $id --hardfile "$batch/rebuilt/installed.hdf"
}
& $python tools/update_report.py report --output "$batch/update-report.json"
& $python tmp/baseline/update_package_coverage.py
```
