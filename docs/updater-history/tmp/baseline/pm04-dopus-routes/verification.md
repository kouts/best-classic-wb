# Directory Opus imaging and archive route verification

These five checks continue the PM-04 Directory Opus work. Two clean-context Luna reviews traced the installed filetype commands and checked the existing fixtures. The runtime checks used WinUAE 4.10.1 with the Batch 22 A1200 68020 profile with Kickstart 47.111, 2 MiB Chip RAM, 128 MiB Z3 RAM and no FPU, the verified Directory Opus candidate disk and read-only input fixtures. Read the underlying stock failures in the [issue log](../../docs/post-migration-issues.md). [Input hashes](input-hashes.json) [Directory Opus candidate inventory](../pm03-pm04-followup/dopus-candidate/install-verification.json)

## ADF and Raw Read

The ADF left-button action and the Raw Read right-button action ran the shipped Directory Opus prompts on a disposable disk. The PM-03 rawread candidate was installed with execute permission for both tests. Both used the same read-only DD FFS disk in DF0. The Raw Read prompt used cylinder 79, exercising all 80 cylinders. [ADF prompt](images/adf-name-prompt.png) [Drive prompt](images/adf-drive-prompt.png) [Raw Read cylinder](images/rawread-cylinder-prompt.png)

| Action | Actual output | Result |
| --- | --- | --- |
| ADF | `Dopus.adf`, 901,120 bytes | Exact match to the floppy |
| Raw Read | `DopusExt.adf`, 903,124 bytes | Exact `UAE-1ADF` output with 160 populated tracks, six empty descriptors and a payload matching the floppy |

The filenames kept a single `.adf` suffix. The closed test disk matched the expected rawread replacement and execute permission plus the test drawer and its two output images. The standard and extended hashes also match the earlier independent Batch 22 diagnostics. [Closed-image verification](images/verification.json) [ADF completion](images/adf-result.png) [Raw Read completion](images/rawread-result.png) [Prior fixture checks](../rawread/rebuilt/smoke-validation.log)

## Archive action selection

Directory Opus **Arc Ext** invokes filetype `User1`. Filetype double-click is a separate action. The first ZIP and TAR double-clicks opened listings and created no extraction payloads. The listing viewer stayed open when the harness clicked the output area. Subsequent clicks in those passes stayed in that viewer. The extraction runner now dismisses the viewer explicitly with Escape. The extraction runs select the fixture and click Arc Ext. Use the actual clicked action and resulting output in future caller notes. [Installed help](../../../src/BestClassicWB/BCWB_Files/Programs/DOpus/s/DirectoryOpus.HLP#L306) [ZIP listing](zip-rar/zip-result.png) [TAR listing](tar-gzip/tar-result.png) [Closed listing trial](zip-rar/verification.json)

## ZIP, RAR, TAR and GZIP

| Arc Ext filetype | Shipped command | Closed-disk result |
| --- | --- | --- |
| ZIP | `UnZIP {f}` | `PM04/zip/Marker.bin`, 2,112 bytes, exact match with `C:unzip` enabled |
| RAR | `UnRAR x {f}` | At the shipped 4,000-byte action stack, the guest restarted despite temporary ixemul 48.0. The destination stayed empty. |
| TAR | `TAR -x -f {f}` | `PM04/tar/Marker.bin`, 1,670 bytes, exact match with `C:tar` enabled |
| GZIP | `GZIP -d {f}` | `PM04/In/gz/Known`, 1,670 bytes, exact match with `C:gzip` enabled and temporary ixemul 48.0. The copied gzip input was removed from its test drawer. |

The filetype slot map comes from the shipped configuration. RAR and GZIP used the SHA-256-pinned 68020 ixemul.library 48.0 added to the guest library search path in RAM. The earlier native runs established minimum version 48 for UnRAR and 47 for GZIP. [Slot map](filetype-slots.json) [ZIP and RAR closed-disk evidence](extract-all/verification.json) [RAR restart](extract-all/rar-result-tasks.txt) [TAR and GZIP closed-disk evidence](tar-gzip-extract/verification.json) [Native RAR prerequisite](../zip-and-rar/rebuilt/verification.md#ram-diagnostics) [Native GZIP prerequisite](../tape-and-compression/rebuilt/verification.md#ram-diagnostics)

## ARC, ARJ and ZOO

| Arc Ext filetype | Shipped command | Closed-disk result |
| --- | --- | --- |
| ARC | `ARC x {f}` | `PM04/arc/MARKER.BIN`, 1,670 bytes, exact match |
| ARJ | `UnARJ x {f}` | `PM04/arj/MARKER.BIN`, 1,670 bytes, and `PM04/arj/SUB/NEST.BIN`, 42 bytes, both exact |
| ZOO | `ZOO x// {f}` | `PM04/zoo/MARKER.BIN`, 1,670 bytes, exact match |

The re-run opened distinct destination drawers and enabled only the three downstream commands. All source fixtures remained in place. The known ARJ date interpretation issue remains open. [Closed-disk evidence](legacy-extract/verification.json) [ARC destination](legacy-extract/arc-return.png) [ARJ destination](legacy-extract/arj-return.png) [ZOO destination](legacy-extract/zoo-return.png) [ARJ dates](../pm03-pm04-followup/verification.md#arj-member-and-archive-dates)

The exploratory pass clicked near the middle of the pane path field and Control+U left text to the right of the caret. WinUAE showed a malformed destination and the closed disk exposed test files in the application drawer. The corrected pass starts at the end of each field, checks both panes before clicking Arc Ext, and rejects disk changes outside the test drawer and intended command changes.

## RAR stack follow-up

With the same RAR fixture and RAM library, a second disposable disk used a 180,000-byte stack for the RAR User1 action. The guard checks the stock CFG hash and changes a single stack field. Arc Ext returned to Directory Opus and the destination contained the exact 2,112-byte member. The original archive remained in place. The closed disk changed the UnRAR execute permission and the intended CFG bytes outside the test drawer. The 68k publisher documented a 150,000-byte stack cookie, and the 180,000-byte setting matches the previously verified direct Shell control. [Stack field and candidate hash](filetype-slots.json) [RAR destination](rar-stack/rar-return.png) [Closed-disk evidence](rar-stack/verification.json) [Publisher notes](../zip-and-rar/research/unrar-68k-amigaos-bin/unrar-3.4.3-68k-amigaos-bin/unrar-3.4.3-68k-amigaos-bin.readme)

PM-06 owns the ixemul adoption decision. Keep the RAR stack change with that review. The verified GZIP and RAR diagnostic paths used the 68020 library.

## Local install and cold boot

The six-file overlay enabled execution on the PM-03 rawread replacement and the stock commands `C:unzip`, `C:tar`, `C:arc`, `C:UnARJ` and `C:zoo`. Install ran in WinUAE on a fresh copy of the preceding two-file Directory Opus candidate. A separate WinUAE process cold-booted the result with the transport absent. The closed image matched the expected OS3.2 label and all 8,689 entries for path, entry type, file length, SHA-256, protection mask and Amiga comment. Compared with original BCWB stock, eight paths changed across the two overlays, with zero additions or removals. Timestamps are outside this inventory check.

The overlay uses the existing dependency set. GZIP and RAR remain diagnostic results pending the PM-06 decision. The baseline pins, customized Directory Opus configuration and releases are unchanged. [Overlay manifest](candidate/manifest.json) [Install and stock comparison](candidate/install-verification.json) [Cold Workbench](cold-boot/end.png)
