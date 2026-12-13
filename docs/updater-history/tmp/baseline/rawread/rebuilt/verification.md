# Batch 22 verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. The manifest maps `C/rawread` with protection mask 2 and an empty comment. The 13,956-byte m68k HUNK has no `$VER` tag. Its exact match in Toni Wilen's Aminet archive is dated 2 December 2001. The primary and Swedish mirror archives and their readme sidecars matched by SHA-256. The separately published readme records the release date in the changelog. The read-only stock scan found only `C/rawread` by path name, with no standalone guide, readme or icon. [Aminet archive](https://se.aminet.net/disk/bakup/rawread.lha) [Aminet readme](https://se.aminet.net/disk/bakup/rawread.readme) [Archive, member and document hashes](../archive-comparison.json) [Installed metadata](../rawread-installed.json)

## Shipped callers

| Owner | Stock reference |
| --- | --- |
| Directory Opus | `Programs/DOpus/s/DirectoryOpus.CFG` contains the **ADF** left-button action and the **Raw Read** right-button action on the same button. Both invoke `RAWREAD -f "{d}{RsEnter ADF archive name}" -u {RsEnter Drive number 0-3}`. Raw Read adds `-e {RsEnter last cylinder 79-82} -r`. The destination comes from the inactive pane. The Directory Opus manifest owns the checked BCWB configuration and the `Programs/DOpus/c/DOpusRT` helper. |
| TSgui | `Programs/TSgui/tsgui.guide` credits Toni Wilen's Rawread code for custom ADFs. The guide still matches the pinned TSgui archive member by SHA-256. TSgui executes its embedded code. |
| WHDLoad | `C/DIC`, `C/RawDIC` and the Expansion copies were verified in batch 5. The `RawDIC` content scan hits are internal `DriveRawRead` names. |

The installer copies rawread through its standard payload copy. The whole-stock scan found the two standalone invocations in Directory Opus and the attribution in the TSgui guide. The new mapping required no BCWB fallback. [Stock content scan](../archive-comparison.json)

## Fresh install and reboot

The package transport verified against its manifest and the manifest verified on stock. The full local build reconstructed 3,459 reference ZIP files, including 2,383 from the catalogue. The install profile booted a SHA-256-identical copy of the vanilla HDF and mounted the final ZIP and the inherited Install and UnZip files on read-only `Reference:`. The installer displayed its completion message after the known transport `TZ` warning. A reboot reached Workbench. The closed hardfile matched the stock volume label and every one of 8,689 entries for paths, types, sizes, file bytes, protection and comments. The ledger traced all 3,813 additions and modifications against vanilla, and the rawread manifest reverified on the fresh HDF. The Directory Opus, TSgui and WHDLoad manifests also reverified. The parity comparison excludes modification times. The repeated build from the committed catalogue produced the same ZIP and source ledger hashes as the mounted build. [Install profile](install.uae) [Completion](install-completion.png) [Rebooted Workbench](rebooted-workbench.png) [Parity report](installed-parity.json) [Mounted source ledger](media/BCWB.sources.json) [Input hashes](run-inputs.json)


## Smoke checks

WinUAE booted independent rebuilt and stock smoke HDFs. Both used a read-only `Reference:` host mount and the batch 21 double-density FFS image in DF0 with its read-only host attribute. The runs had separate disposable DF1 images, which retained their initial bytes. Network emulation was disabled. Image writes went to `RAM:` and the guest copied evidence to `SYS:Batch22Smoke`. [Rebuilt profile](smoke.uae) [Stock profile](stock-smoke.uae) [Input hashes](run-inputs.json)

**Direct Shell.** The installed command printed `file is not executable` and returned 10 in both standard and extended modes on each guest. [Rebuilt screen](rebuilt-direct.png) [Stock screen](stock-direct.png) [Guest script](smoke-media/direct)

**Directory Opus.** `C:WBLoad` opened the shipped configuration with `SYS:` as source and `RAM:` as destination. Left-clicking **ADF** prompted for the image name and unit. Right-clicking invoked **Raw Read** and also prompted for the last cylinder. Both guests accepted unit 0, and Raw Read accepted cylinder 79. Both actions stopped when `Programs/DOpus/c/DOpusRT` reported `file is not executable` and return code 10. Neither action produced an image. The output window still accepted Shell commands. A fresh session allowed each action to be tested independently. [Rebuilt ADF action](rebuilt-dopus-standard-result.png) [Stock ADF action](stock-dopus-standard-result.png) [Rebuilt Raw Read cylinder request](rebuilt-dopus-cylinder-prompt.png) [Stock Raw Read cylinder request](stock-dopus-cylinder-prompt.png) [Rebuilt Raw Read result](rebuilt-dopus-extended-result.png) [Stock Raw Read result](stock-dopus-extended-result.png)

**RAM diagnostic.** Both guests ran copies of the installed command with execute permission enabled only on `RAM:rawread`. Each read covered cylinders 0 through 79 and returned 0. The command appended `.adf` even when the supplied file name already ended in `.adf`. The guest listing records those literal names. The evidence export uses single-extension filenames. [Rebuilt listing](rebuilt-guest-output/ram-files.log) [Stock listing](stock-guest-output/ram-files.log) [Diagnostic script](smoke-media/diagnostic)

| Output | Bytes | Verification |
| --- | ---: | --- |
| Standard ADF | 901,120 | Both images match DF0 byte-for-byte. SHA-256 `0c57f161b02ad0901bb22ed7b81d3027518308e216b5b32bc25ce2bb1f6daead`. |
| Extended ADF | 903,124 | Both images have the `UAE-1ADF` signature, 160 populated AmigaDOS tracks and six empty track records. The payload matches DF0 byte-for-byte. SHA-256 `9bc337c76e077457b5189887012dfcd0428162ae21e28a931dd53eebbeaab508`. |

Both smoke HDFs gained only `Batch22Smoke` and its evidence files. The control hardfiles and floppy fixtures matched their starting hashes. The runtime fixture covers a standard FFS disk through cylinder 79 in both modes. Non-AmigaDOS disks and cylinders 80 through 82 were outside this check. [Rebuilt smoke diff](rebuilt-smoke-diff.json) [Stock smoke diff](stock-smoke-diff.json) [Validation](smoke-validation.log) [Issue log](../../../docs/post-migration-issues.md#disk-image-tools)

## Reproduce the build

Run from the repository root in PowerShell with the package Python environment, 7-Zip and the Amiga LZX CLI on PATH. Choose new output names.

~~~powershell
$py = 'tmp/package-venv/Scripts/python.exe'
$cache = 'tmp/baseline/distribution-archives'
$batch = 'tmp/baseline/rawread/rebuilt'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $py tools/update_report.py fetch-pinned --archives $cache
& $py tools/package.py build rawread --archives $cache --output "$batch/rawread-recheck.hdf"
& $py tools/package.py verify rawread --hardfile "$batch/rawread-recheck.hdf"
& $py tools/package.py verify rawread --hardfile $stock
& $py tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/BCWB-recheck.zip"
~~~

Mount a fresh copy of vanilla and expose the new ZIP at `Reference:BCWB.zip` alongside the Install wrapper and UnZip. Run `Execute Reference:Install`, confirm the prompt, reboot and close WinUAE. Use the source ledger from the mounted ZIP.

~~~powershell
$installed = "$batch/installed-recheck.hdf"
& $py tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/BCWB-recheck.sources.json" --report "$batch/parity-recheck.json"
& $py tools/package.py verify rawread --hardfile $installed
& $py tmp/baseline/update_package_coverage.py
~~~

For each smoke run, mount a separate HDF copy with read-only `Reference:` and DF0. Keep the left Directory Opus pane active and the right pane at `RAM:`. Run the direct Shell script, open Directory Opus using `Execute Reference:op` and left-click the ADF button. Enter `dopus.adf` and drive `0`. Repeat in a fresh Directory Opus session using the right button, `dopus-ext.adf`, drive `0` and cylinder `79`. Use `Execute Reference:op-results` to retain any image or record its absence. `Execute Reference:diagnostic` runs both modes from the RAM copy and exports the resulting images. Close WinUAE before collecting and validating. [Guest scripts](smoke-media/) [Directory Opus request driver](invoke-dopus-read.ps1) [Evidence extractor](collect-smoke.py) [Validator](validate-smoke.py)

~~~powershell
& $py "$batch/collect-smoke.py" rebuilt
& $py "$batch/collect-smoke.py" stock
& $py "$batch/validate-smoke.py"
~~~

