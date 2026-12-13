# Batch 49 XCourier and XEN verification

The two manifests switch only the descriptor source mappings. Both pins use the same HstWB ClassicWB OS39 28.2.1 archive and nested ZIP already used by the catalogue. The six MagicWB 2.1p strike mappings are retained. The package transport hardfiles and closed fresh install both verified all eight files and two drawers by SHA-256 and Amiga metadata. [Source evidence](../evidence.md) [Mapping check](mapping-verification.log) [Transport checks](transport-verification.log) [Installed package checks](manifest-verification.log)

## Rebuild and cold-boot parity

The Windows build reused the existing pinned archive cache and Amiga LZX CLI. The complete builder verified all 3,459 shipped file contents against the published 2.1.12 ZIP, with 2,819 files sourced through the catalogue. Its ZIP matched the prior verified Batch 47 build byte for byte with SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The ledger differs from Batch 47 only for the two descriptor source mappings. The mounted ZIP and build output have the same SHA-256. [Archive checks](archive-check.log) [Build log](distribution-build.log) [Final ledger](final/BestClassicWB.sources.json) [Mounted input hashes](install-inputs.sha256)

WinUAE 4.10.1 booted a hash-matched copy of the vanilla AmigaOS 3.2.2.1 hardfile. The routine profile used A1200 AGA, Kickstart 47.111, a 68020 with 68882, 2 MiB of Chip RAM, 128 MiB of Z3 RAM and the stock DH0 geometry. Socket emulation and automatic CD mounting were disabled. The installer harness and UnZip ran from read-only Reference: together with the final ZIP. The installer displayed the known TZ warning, accepted the confirmation and reported completion. A new WinUAE instance cold-booted the installed hardfile with the installer media detached. It reached Workbench. [Install profile](install.uae) [Mount log](install-mounts.log) [Confirmation](install-confirm.png) [Completion](install-end.png) [Cold-boot profile](reboot.uae) [Rebooted Workbench](rebooted-workbench.png)

With WinUAE closed, the whole-install verifier matched the volume label `OS3.2` and all **8,689** stock entries by path spelling, type, file size, file SHA-256, protection mask and comment. It traced 3,813 added or changed entries. The parity verifier excludes modification times. The stock HDF was read as a reference. [Full parity report](installed-parity.json) [Verifier log](parity-verification.log)

## Paired diskfont smoke

Separate stock and rebuilt disposable hardfiles used the routine 68020/68882 configuration. AmigaOS `diskfont.library` loaded each family and pixel height below through `OpenDiskFont`. The Batch 17 probes checked the requested height and style, installed metrics, and every byte of each returned glyph bitmap. [Stock profile](routine-stock-smoke.uae) [Rebuilt profile](routine-rebuilt-smoke.uae) [Guest script](smoke-media/FontBody) [Probe source](../../fonts/rebuilt/make-font-probes.py)

| Family | Styles and heights | Glyph bitmap bytes checked |
| --- | --- | --- |
| topaz6 | Extended 8 px | 1,136 |
| XCourier | Regular 11, 13 and 15 px | 2,112, 2,912 and 2,910 |
| XEN | Regular 8, 9 and 11 px | 1,360, 1,206 and 2,486 |


Both routine-profile guests returned 0 for all seven probes and compared 14,122 glyph bitmap bytes per guest. The 615-byte guest logs are byte-identical with SHA-256 `a2de1ef478102c46c87524c23a9fb5141f2b4cb0c3a7846041efdd12021de471`. Both Font Preferences windows showed XEN 11 for System Default Text and Helvetica 13 for Workbench Icon Text and Screen Text. Both smoke hardfiles and their reference images retained their starting SHA-256, and the closed smoke copies verified both manifests. [Paired results](routine-paired-smoke.json) [Stock guest log](routine-stock-guest-output/fonts.log) [Rebuilt guest log](routine-rebuilt-guest-output/fonts.log) [Stock Font Preferences](routine-stock-font-prefs.png) [Rebuilt Font Preferences](routine-rebuilt-font-prefs.png) [Pre-run hashes](routine-smoke-hdf-before.sha256) [Post-run hashes](routine-smoke-hdf-and-logs-after.sha256)

The preliminary smoke run inherited Batch 17's 68020 NoFPU profile and also returned seven identical passes per guest. Both routine smoke guests initially showed the known blank cold-start screen and reached Workbench after a soft reset. The fresh installed system itself reached Workbench on its separate cold-boot check. The smoke probes cover diskfont loading and the Font Preferences display. [Preliminary logs](paired-smoke.log) [Stock cold capture](routine-stock-smoke-cold.png) [Rebuilt cold capture](routine-rebuilt-smoke-cold.png)

