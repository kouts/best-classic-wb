# Batch 35 verification

Batch 35 is committed locally in d27e051. The three manifests cover 31 stock files and one drawer. Every file has Amiga protection mask 2 and an empty comment. Libs/compressors has mask 0 and an empty comment. The shared ancestors, literal installed paths and SHA-256 checks are recorded in the source audit. [Metadata and archive comparison](../archive-comparison.json) [Callers and plug-in versions](../caller-trace.md) [FFS and installed manifest checks](manifest-verification.log)

| Manifest | Exact public archive matches |
| --- | --- |
| PowerPacker | The 37.8 020+ file and English readme match Kev Harrison's archive. The Exec library base reports 37.7 on both guests. |
| PPLoadSeg020 | The 39.1 executable and English manual match the same archive. |
| XPK | The 5.2 master, English guide and 16 base plug-ins match the XPK user release. CRM2 and CRMS match Crunch-Mania 1.91t. The pinned BetterWB Bonus ZIP supplies the other seven plug-ins. |

The XPK archive's alternative 68020 HFMN, MASH, RAKE and SQSH builds differ. The standalone Aminet PWPK 1.0 and RDCN 2.2 candidates also differ. First publisher archives for BLZW, ENCO, FEAL, IDEA, LHLB, PWPK 0.92 and RDCN 3.1 remain unverified. BetterWB provides exact public copies. AmiCD 8 lists XPWPK092.LHA, an unresolved first-release lead. [PowerPacker release](https://se.aminet.net/util/libs/pplib020.lha) [XPK user release](https://se.aminet.net/util/pack/xpk_User.lha) [Crunch-Mania archive](https://se.aminet.net/util/pack/CrMv191t.lha) [BetterWB Bonus ZIP](https://raw.githubusercontent.com/henrikstengaard/betterwb-package/9a2d320d9cc4bb19c5895dc71988148010e1de0f/package/BetterWB3.zip) [AmiCD 8 listing](https://lnx.webxprs.com/amigamania/web/wp-content/uploads/2019/04/AMICD-8.pdf)

## Fresh AmigaOS 3.2.2.1 install

WinUAE 4.10.1 booted a checksum-identical working copy of the vanilla hardfile. The read-only Reference share held the final ZIP with SHA-256 bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5. The installer displayed the known UnZip missing-TZ warning and reported completion. A fresh WinUAE process then cold-booted the resulting hardfile to Workbench with the installer share absent. The committed catalogue reproduced the exact ZIP and source ledger. [Initial hardfile hashes](initial-hardfiles.log) [Install input hashes](install-inputs.sha256) [Mounts](install-mounts.log) [Installer completion](install-completion.png) [Cold-booted Workbench](rebooted-workbench.png) [Final ledger](final/BCWB.sources.json) [Committed build comparison](commit-final/verification.log)

All **8,689 entries** matched stock by literal path, entry type, file length and SHA-256, protection mask and Amiga comment. The three compared volumes are labelled OS3.2. The verifier traced 3,813 added and substantively changed paths. Modification times are outside the comparison. [Full parity report](installed-parity.json) [Verifier output](parity-verification.log) [Verified file hashes](verified-files.sha256)

## Paired stock entry points

The disposable stock and rebuilt copies used the established 68020/68882 profile, with an 8 MiB configured JIT cache, 32-bit addressing, maximum CPU speed, cycle-exact timing disabled and networking disabled. The fixture share was read-only. The test harnesses and inert fixture executables ran from RAM. The libraries loaded through their installed paths at stock protection. The HDF diffs were confined to the evidence drawer. [Stock live configuration](stock-smoke-mounts.log) [Rebuilt live configuration](rebuilt-smoke-mounts.log) [Fixture hashes](fixture-hashes.txt) [Stock diff](stock-smoke-diff.json) [Rebuilt diff](rebuilt-smoke-diff.json)

| Route | Result on both copies |
| --- | --- |
| Shipped PPLoadSeg020 | Direct Shell launch returned 10 and reported file is not executable. The plain HUNK loaded through DOS LoadSeg and UnLoadSeg at −150 and −156, and the Shell invocation returned its expected code 7. Fresh stock startup left the patch inactive. The packed HUNK returned a null segment (probe code 20), and the Shell rejected it with 10. |
| PowerPacker | The probe used Exec OpenLibrary at minimum 37 and ppLoadData at −30 with DECR_NONE. It checked all 552 bytes decoded from the 88-byte PP20 HUNK. The host independently compared the exported decoded bytes after reading the probe's four-byte version header. File version 37.8 and runtime version 37.7 reproduced on stock. |
| XPK LHLB | Exec opened the installed xpkmaster 5.2. XpkPack at −42 and XpkUnpack at −48 used named files and method LHLB. The LHLB 1.0 and lh.library 1.8 route recovered all 1,740 marker bytes. The XPKF header identifies LHLB and the single packed data chunk holds 84 bytes. |
| XPK RLEN | The same vectors used RLEN 1.3 and recovered all 1,740 bytes. Its packed chunk holds 1,755 bytes, an expansion for this marker. Both XPK containers matched byte for byte across guests. |
| XPK XFD fallback | XpkUnpack with XPK_UseXfdMaster=1 restored the marker from a 140-byte foreign PP20 stream via xfdmaster 39.15's internal PowerPacker Data recognizer. The explicit off control rejected the stream without output. |

[Stock guest log](stock-guest-output/smoke/results.log) [Rebuilt guest log](rebuilt-guest-output/smoke/results.log) [Stock console](stock-smoke-result.png) [Rebuilt console](rebuilt-smoke-result.png) [Byte and chunk validation](smoke-validation.json) [Probe generator](prepare-smoke.py) [XPK developer FD and tags](https://aminet.net/package/util/pack/xpk_Develop) [PowerPacker developer FD](https://se.aminet.net/util/libs/pplib16.lha) [PP20 reference decoder](https://github.com/temisu/ancient/blob/master/src/PPDecompressor.cpp)

## Separate RAM diagnostic

On each new disposable copy, LoadSeg first rejected the packed HUNK. The guest copied the shipped command to RAM, enabled execution on the copy and ran it. The banner says PPLoadSeg 2.0. The patch reported installation and returned 0. Plain and packed LoadSeg both succeeded after activation. The Shell then ran either HUNK and returned its expected code 7. The on-disk command and startup files retained their stock bytes and protection. [Stock diagnostic](stock-guest-output/diagnostic/results.log) [Rebuilt diagnostic](rebuilt-guest-output/diagnostic/results.log) [Stock diagnostic diff](stock-diagnostic-diff.json) [Rebuilt diagnostic diff](rebuilt-diagnostic-diff.json)

The direct vector test used LoadSeg. NewLoadSeg was identified statically. PWPK, other XPK methods, ProPack through XFD, encrypted data, packed OS libraries and devices, external application callers and other CPU or real hardware profiles remain outside runtime coverage. The initial stock probe assumed the library base would match the on-disk 37.8 version and stopped before decoding. The final probe recorded the actual version field and independently verified the decoded bytes. [Exploratory log](exploratory/stock-guest-output/results.log) [Issue log](../../../docs/post-migration-issues.md#batch-35-executable-compression-libraries)

## Reuse the setup

Run build-final.ps1 from the repository root. For a new installation, use the install profile and a newly named vanilla working copy in the writable DH0 slot. Mount the batch media read-only, boot, run Execute Reference:Install from vanilla Workbench and confirm the installer. Cold-boot in a new process with the installer share removed, then close WinUAE before comparing. The existing installed.hdf is the verified build. The batch-local executable, ROM pointer, IPC scripts and screenshot spool remain available. [Install profile](install.uae) [Cold reboot profile](reboot.uae) [Build script](build-final.ps1) [WinUAE version](winuae-version.txt)

Generate fixtures with prepare-smoke.py and run the stock and rebuilt smoke and diagnostic phases with run-smoke.ps1. Give repeat runs new HDF names. The runner captures WinUAE's configuration and exports the evidence drawer after closing the guest. The validator checks each result against the fixtures and compares both sides. [Paired runner](run-smoke.ps1) [HDF collector](collect-smoke.py) [Validator](validate-smoke.py)
