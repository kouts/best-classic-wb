# Batch 52 NewMeter and TinyMeter verification

Local commit `78930ad` maps 207 files and 14 drawers. Two pinned archives supply 198 exact files, and nine matching BCWB inputs preserve the NewMeter 1.431 executable copies, serialized icons, Tooltypes document and saved TinyMeter preferences. The native transport, closed stock HDF and fresh rebuilt HDF each passed the package verification for literal paths, masks, comments and SHA-256. The source ledger differs from Batch 51 only for the 207 owned files. Each keeps its stock digest. [Source evidence](../evidence.md) [Pinned archive log](archive-check.log) [Transport check](transport-verification.log) [Stock check](stock-manifest.log) [Rebuilt check](rebuilt-manifest.log) [Ledger delta](ledger-diff.json) [Final source ledger](final/BestClassicWB.sources.json)

## Fresh install and cold boot

WinUAE 4.10.1 used the established A1200 AGA setup with Kickstart 47.111, 68020, 68882, 2 MiB Chip RAM, 128 MiB Z3 RAM, stock DH0 geometry, socket emulation disabled and host CD automapping disabled. The initial install image matched the vanilla AmigaOS 3.2.2.1 hardfile by SHA-256 before boot. The guest used the stock installer with the established guest Install wrapper and UnZip on read-only Reference:. The 3,459-file final ZIP and the mounted copy both have SHA-256 bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5, also the Batch 51 rebuilt ZIP hash. [Install inputs](install-preliminary-hashes.json) [Mounted ZIP hashes](install-zip-hashes.json) [Build log](distribution-build.log) [Mount log](install-mounts.log) [Install profile](install.uae)

The installer displayed the known missing-TZ warning, accepted confirmation and reported completion. A new WinUAE process cold-booted the installed HDF into Workbench with Reference: detached. The full read-only comparison of the closed HDF matched the OS3.2 volume label and all 8,689 stock entries by literal path, type, size, content hash, protection mask and comment. It traced 3,813 added or changed paths and eight removals. Modification times are outside the established parity comparison. [Confirmation](install-confirm.png) [Completion](install-completion.png) [Reboot profile](reboot.uae) [Rebooted Workbench](rebooted-workbench.png) [Parity log](parity-verification.log) [Installed parity](installed-parity.json)

## NewMeter through normal WBStartup

Both matched disposable images booted Workbench with the stock WBStartup pair, without launching the expansion executable or changing the stock stack, tooltypes or protection. The visible date/time, CPU, Chip RAM and Fast RAM meter appeared in the top right. Each routine smoke profile mounted the same read-only Reference: fixture. The harness used a soft reset after each initial blank smoke-guest frame and waited for Workbench and the shipped NewMeter startup delay.

| Shipped Fast RAM reading | Stock | Rebuilt |
| --- | ---: | ---: |
| Before allocation | 132,322,280 bytes | 132,322,280 bytes |
| With the RAM fixture loaded | 127,624,208 bytes | 127,624,208 bytes |
| After deleting the RAM copy | 132,150,288 bytes | 132,150,288 bytes |

The expected result was a visible drop in free Fast RAM while the 4,456,448-byte marker was resident, then a rise after deletion. Both screenshots showed the Fast RAM bar fill increasing from 22 to 66 warm-colored pixels in the checked strip and returning to 22. Both exported copies matched the fixture bytes exactly, SHA-256 f9411c0f3571479b63b52272fd3dd435c52301c88685b2e98dc2f54ade5df384. On each disposable disk the sole filesystem delta was the exported fixture. CPU showed 100% in the recorded samples on both systems. The publisher describes an idle-task 100% fix in 1.445. This check covers startup and RAM response on the matched A1200 profiles. CPU accuracy, the alternate expansion-icon launch, RTG, Wi-Fi, sensor and locale-specific runtime routes remain outside the fixture. [Stock before](stock-newmeter-before.png) [Stock filled](stock-newmeter-filled.png) [Stock cleared](stock-newmeter-cleared.png) [Rebuilt before](rebuilt-newmeter-before.png) [Rebuilt filled](rebuilt-newmeter-filled.png) [Rebuilt cleared](rebuilt-newmeter-cleared.png) [Pixel counts](newmeter-pixel-validation.json) [Fixture and closed-image checks](newmeter-image-validation.json) [Publisher changelog](https://thomas-rapp.hier-im-netz.de/downloads/newmeter.readme)


## Optional TinyMeter 4.31 on separate copies

TinyMeter stayed dormant in the normal tests. On another pair of disposable copies, the guest cloned the three shipped Enable files into WBStartup and Prefs/Env-Archive. That follows the historical BCWB enable layout with its current drawer name. The NewMeter WBStartup pair was moved into a hold drawer on those copies to isolate the display. No executable protection, icon settings or preferences bytes were changed. The native copies retained the original SHA-256 values, masks and comments.

After booting Workbench again, TinyMeter appeared without a manual launch. It was still absent in the early Workbench capture and visible by the first post-allocation capture. Both meters showed the configured Memory, Largest, CPU free and date labels. Memory read 129,404,792 bytes free with the same marker in RAM: and 133,930,552 bytes free after deletion on both guests. The Largest free-block numbers and CPU readings varied between samples. This is an optional activation and visual update check. The entered preference still names the absent legacy Leather path. The check did not establish custom background rendering, preferences editing or launcher behavior. The exact fixture byte round trip was verified during the NewMeter tests.

Only the expected activation copies and NewMeter moves persisted on the optional images. Both reference HDFs kept their initial SHA-256 throughout the tests. No diagnostic changes were made to the parity hardfile. [Activation script](smoke-media/tinyenable) [Activation byte checks](tiny-prepare-image-validation.json) [Stock loaded](stock-tinymeter-filled.png) [Stock cleared](stock-tinymeter-cleared.png) [Rebuilt loaded](rebuilt-tinymeter-filled.png) [Rebuilt cleared](rebuilt-tinymeter-cleared.png) [Final image and reference hashes](tinymeter-image-validation.json)

## Reuse the WinUAE setup

Use the existing Batch 52 profile and guest Install and UnZip wrapper as a template. Create a new writable copy of the verified vanilla image for a subsequent install, and mount the later batch's final ZIP as BCWB.zip on its read-only Reference: share. Keep the Batch 52 closed installed.hdf as parity evidence. To repeat smoke testing, use new copies for the routine and optional runs, run the preparation step before rebooting into the TinyMeter test, and keep the reference images closed. [Install profile](install.uae) [Guest install wrapper](media/Install) [Profile starter](start-profile.ps1) [Guest smoke runner](run-meter-smoke.ps1) [Build instructions](../../../../packages/README.md)

