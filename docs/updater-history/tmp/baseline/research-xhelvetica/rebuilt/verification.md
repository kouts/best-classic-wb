# Batch 50 XHelvetica verification

The manifest sources the 11-pixel strike from the FUNET MagicWB 1.2p LhA. The 9- and 13-pixel strikes come from the existing MagicWB 2.1p pin. The checked BCWB descriptor preserves the stock 9, 13, 11 order. Archive verification and the package transport check passed for four files and one drawer. All four files have protection mask 2, the drawer has mask 0, and all five comments are empty. The closed stock and rebuilt installed images passed the XHelvetica manifest check. [Source research](../evidence.md) [Archive checks](archive-check.log) [Transport checks](transport-verification.log) [Installed manifest checks](manifest-verification.log)

## Fresh rebuild and WinUAE parity

The distribution builder verified all 3,459 shipped files against the published BestClassicWB 2.1.12 ZIP, including 2,819 sourced through the catalogue. The final ZIP is byte-identical to Batch 49 at SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The source ledger changes one mapping, `Fonts/XHelvetica/11`, with the same resulting SHA-256. [Build log](distribution-build.log) [Source ledger](final/BestClassicWB.sources.json) [Ledger comparison](ledger-diff.json)

WinUAE 4.10.1 used the routine A1200 AGA profile with Kickstart 47.111, 68020 and 68882, 2 MiB Chip RAM, 128 MiB Z3 RAM and the stock DH0 geometry. Socket emulation and automatic host CD mounting were disabled. The initial hardfile matched the vanilla AmigaOS 3.2.2.1 image by SHA-256. The mounted ZIP matched the final build and was read-only on Reference: with the existing Install and UnZip files. The vanilla Workbench uses a gray backdrop, so visual confirmation was used when the installed Workbench readiness check timed out. The install displayed the known TZ warning and completed. WinUAE was closed, relaunched with installer media detached, and closed after the fresh install cold-booted to Workbench. [Input hashes](install-inputs.json) [Install profile](install.uae) [Mounts](install-mounts.log) [Vanilla Workbench](install-vanilla.png) [Installer confirmation](install-confirm.png) [Installer completion](install-completion.png) [Cold-boot profile](reboot.uae) [Cold-boot Workbench](rebooted-workbench.png)

With WinUAE closed, the whole-install verifier matched volume label `OS3.2` and all **8,689** stock entries by literal path, type, size, file SHA-256, protection and comment. It traced 3,813 added or changed paths with zero stock-to-rebuilt differences. Modification time is outside this comparison. [Parity report](installed-parity.json) [Parity log](parity-verification.log)

## Paired XHelvetica probes

On separate disposable stock and rebuilt hardfiles, the Batch 18 probes loaded each regular XHelvetica strike through `diskfont.library/OpenDiskFont`. They checked the designed font and its metrics and compared every returned glyph bitmap byte against the installed stock strike data. The probe files were mounted read-only. [Probe source](../../fonts-and-font-library/rebuilt/make-probes.py) [Guest script](smoke-media/FontBody)

| Height | Width | Baseline | Row stride | Bitmap bytes |
| ---: | ---: | ---: | ---: | ---: |
| 9 | 5 | 6 | 240 | 2,160 |
| 11 | 6 | 8 | 260 | 2,860 |
| 13 | 7 | 9 | 272 | 3,536 |

Both guests returned 0 for all three probes and compared **8,556** bitmap bytes per copy. The 296-byte guest logs are byte-identical at SHA-256 `a8f5df997db86fdea5dfa8329681673b1ab9b2a1a7ac371a84d8eb9437f70550`. Both smoke guests initially displayed the known blank cold-start screen. A soft reset brought each to Workbench. Both reference hardfiles and both smoke copies kept their starting SHA-256 values and the two closed smoke copies passed manifest verification. [Stock profile](routine-stock-smoke.uae) [Rebuilt profile](routine-rebuilt-smoke.uae) [Paired results](paired-smoke.json) [Stock log](routine-stock-guest-output/fonts.log) [Rebuilt log](routine-rebuilt-guest-output/fonts.log) [Initial image hashes](smoke-before.json) [Final image and log hashes](smoke-after.json)
