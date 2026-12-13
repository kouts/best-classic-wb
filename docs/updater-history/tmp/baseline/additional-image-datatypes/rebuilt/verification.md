# Batch 16 additional image datatypes verification

BestClassicWB 2.1.12 on AmigaOS 3.2.2.1 in WinUAE 4.10.1. Three manifests cover 13 installed files. All use stock protection mask 2 and an empty comment. Nine match pinned archive members by SHA-256, and four use checked BCWB icons. The catalogue now covers 2,145 installed files and 257 drawers across 44 entries, with zero ownership overlaps. [Archive comparison](../archive-comparison.json) [Coverage](../../package-coverage.json)

## Sources and ownership

| Package | Evidence |
| --- | --- |
| Targa 43.1 | Arthur Pijpers's 8,312-byte 68000 class matches stock by SHA-256. The 8,012-byte 68020 build differs. The class embeds 43.1 dated 2 March 1996, while the matching guide identifies the 43.1 release dated 2 March 1997. The descriptor matches filenames with the #?.tga pattern. The English guide retains the installed lowercase targa.guide spelling. The BCWB icon preserves its AddDataTypes tool and artwork. |
| TIFF 43.2 | Bert Wynants's archive supplies one 28,924-byte 68k class with embedded identification TIFF 43.02 dated 13 May 1996. The bundled English guide is revision 1.07. The TIFF descriptor identifies itself as 43.01. Its compiled recognizer accepts both II and MM byte orders. The other two descriptors match the akTIFF archive and name akTIFF.datatype, which is absent from both installed inventories. All three descriptor icons use checked BCWB artwork with AddDataTypes or C:AddDataTypes as their default tool. |
| fixiff 1.0 | Henryk Richter's 6,476-byte command matches ILBMdt/C/fixiff in the pinned 47.6 archive. Its version string is dated 21 February 2021. The existing ILBM manifest owns the English readme that documents the repair command and its switches. |

These are added paths on the AmigaOS 3.2.2.1 baseline. The stock installer copies them with the BCWB payload. Its datatype class moves and JPEG descriptor removals apply to Batch 15, and its explicit execute-permission changes apply to FBlit, FText and FPPrefs. Stock startup runs AddDataTypes REFRESH QUIET. The shared BCWB Workbench default icon Prefs/Env-Archive/Sys/def_tiff.info uses SYS:Utilities/MultiView and remains part of the shared defaults, following the ILBM and JPEG default icons. The catalogue entries use the existing system directories and picture.datatype. Upstream TIFF installer-only files, the TIFF prefs editor and its localized catalogs are absent from stock. [Stock installer](../../BCWB-v2.1.12-installer) [Targa archive](https://aminet.net/util/dtype/targadtype.lha) [TIFF archive](https://se.aminet.net/util/dtype/TIFFDT.lha) [akTIFF archive](https://se.aminet.net/util/dtype/akTIFF-dt.lha) [ILBM 47.6 archive](https://web.archive.org/web/20240509074210id_/http://de6.aminet.net/util/dtype/ILBMdt.lha)

## Full rebuild and installation

The shared cache verified every archive pin. Each new manifest verified against its transport hardfile, the stock image and the rebooted rebuild. The full build checked all 3,459 published files and sourced 2,145 through the catalogue. The exact mounted ZIP hashes to bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5. Its SHA-256 also matches the Batch 15 transport because the source change preserves all ZIP bytes. The Batch 16 source ledger records the new mappings. [Archive checks](archive-check.log) [Package checks](package-check.log) [Build log](build.log) [Batch 16 ledger](media/BCWB.sources.json)

The reused A1200 install profile mounted the rebuilt ZIP and guest helpers on read-only Reference:. Its writable hardfile was a SHA-256-identical vanilla AmigaOS 3.2.2.1 copy. The guest ran the unchanged installer through the Reference:Install wrapper and rebooted to Workbench. After WinUAE closed, all 8,689 entries matched stock by path spelling, type, file bytes, protection and comment. The volume label also matched. The report traces 3,813 added or changed paths with zero unattributed paths. The comparison excludes modification times. [Installer prompt](install-confirmation.png) [Installation complete](install-completion.png) [Rebooted Workbench](rebooted-workbench.png) [Parity report](installed-parity.json)

The same UnZip helper and wrapper printed the missing TZ warning with the published ZIP in Batch 15's vanilla control. The current helpers and published ZIP comparison copy match the earlier control inputs by SHA-256. The rebuilt installer proceeded to completion after the warning. [Batch 16 prompt](install-confirmation.png) [Published-ZIP control prompt](../../image-datatypes/rebuilt/stock-control-prompt.png) [Prior control input hashes](../../image-datatypes/rebuilt/run-inputs.json)

The repeat build matched the mounted ZIP and Batch 16 source ledger by SHA-256. [Repeat build](final-check/build.log) [Repeat ledger](final-check/BCWB.sources.json)

## fixiff repair

The stock and rebuilt install images each supplied a separate disposable diagnostic hardfile. Both direct Shell calls to SYS:C/fixiff reported file is not executable and returned 10. The fixture was read-only and the failed call produced no output. Workbench then ran the checked executable from a RAM copy with execute permission enabled. That CLI invocation returned 0 on both guests.

The fixture is a 128 by 80, two-plane, uncompressed ILBM whose FORM size overstates the actual chunk by 32 bytes. fixiff reported the mismatch and corrected the FORM size field from 2,652 to 2,620. Each 2,628-byte output matched the expected ILBM by SHA-256 and differed from the malformed input only in that field. The test exercises one FORM-length repair. The usage guide also covers run-length repairs, BODY trimming or padding, NOMASK and ADDGRAB. Those paths were outside the fixture. The installed executables retained stock protection. [Fixture hashes](fixtures.json) [Guest commands](smoke-media/FixBody) [Rebuilt Shell log](rebuilt-guest-output/fixiff.log) [Stock Shell log](stock-guest-output/fixiff.log) [Repair byte comparison](fixiff-results.json)

## MultiView runtime checks

Separate disposable stock and rebuilt copies used the same 68020 A1200 profile with no FPU and a read-only Reference: mount. Workbench's Execute command opened all three 128 by 80 uncompressed 24-bit fixtures in MultiView. Exec's library list showed that each selected class gained one open reference during viewing, and returned to zero on close. Both guests displayed all three images without a datatype warning. [Fixtures](fixtures.json) [Live class and viewport results](smoke-results.json)

| Fixture | Class used by both copies | Captures |
| --- | --- | --- |
| Top-origin Targa | targa.datatype 43.1 | [Rebuilt](rebuilt-swatches.png) [Stock](stock-swatches.png) |
| Little-endian II TIFF | TIFF.datatype 43.2 | [Rebuilt](rebuilt-little.png) [Stock](stock-little.png) |
| Big-endian MM TIFF | TIFF.datatype 43.2 | [Rebuilt](rebuilt-big.png) [Stock](stock-big.png) |

Both TIFF byte orders used Wynants's class. The library snapshots show no loaded akTIFF class. The three fixtures encode the same swatches and produce identical 128 by 80 viewports within each guest. Across guests, 637 of 10,240 viewport pixels differed for each image on the shared AGA Workbench screen. Both guests showed the same swatch layout. The run covers these formats and the default Workbench display mode. [Stock display issue log](../../../docs/post-migration-issues.md#image-datatype-display)

The smoke profiles initially showed blank guest captures. A soft reset brought both to Workbench. The smoke and diagnostic hardfiles matched their original images by SHA-256 after WinUAE closed. [Rebuilt and stock boot captures](rebuilt-smoke-cold-start.png) [Stock cold capture](stock-smoke-cold-start.png) [Run hashes](run-inputs.json)
