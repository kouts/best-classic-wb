# WinUAE palette and runtime dependency recheck

Compare the original published 2.1.12 install, the verified Batch 56 rebuild, and a second independent installation from the published ZIP. All three source disks have the `OS3.2` label and match across all 8,689 installed paths by entry type, bytes, protection and comments. Each WinUAE 4.10.1 run uses a fresh writable copy, an isolated screenshot drawer and read-only fixtures. [Source inventories](control-parity.json) [Local runner](run-palette.ps1)

## WBDock

**Disposition: Reproduced on stock.** The new stock and rebuilt captures match the earlier stock variant exactly. The independent published installation matches the earlier rebuilt variant exactly. The two variants differ at 405 pixels in the recorded dock region. Each session kept its variant from Workbench readiness through the settled desktop and startup probe. [Dock comparison and live libraries](dock-comparison.json) [Earlier reference captures](../startup-and-installer/rebuilt/visual-recheck.json)

| Current WinUAE session | Pixels different from earlier stock | Pixels different from earlier rebuilt |
| --- | ---: | ---: |
| Original stock | 0 | 405 |
| Batch 56 rebuild | 0 | 405 |
| Independent published ZIP install | 405 | 0 |

The paired profile follows the saved A1200 68020/68882 configuration. Exec task snapshots show WBDock in all three sessions. The full sampled library names, versions and open counts match at each stage, including graphics.library 47.10 and icon.library 51.4. The live FullPalette settings, RAM Disk icon and exports through the `MUI:` and `Miami:` assigns match. Only the test evidence drawer was added to the disposable disks. The source disks retained their hashes. The tests reproduce both color variants on stock. They leave the exact cause of the palette selection and individual unsuccessful library requests unmeasured. [Runtime settings and probe outputs](dock-probe-outputs.json) [A1200 profile](dock-stock/test.uae)

## MultiView

**Disposition: Reproduced on stock.** The original stock install reproduced the earlier stock viewport and the independent published install reproduced the earlier rebuilt viewport pixel for pixel in all six shared-screen fixtures. In this run the independent stock and rebuild also matched one another. The stock-to-stock differences are the same size as the original reported stock-to-rebuild differences. [Archived and current viewports](shared-view-historical-comparison.json) [Current comparisons and class checks](view-comparison.json)

| Shared Workbench fixture | Pixels different between the two stock installs | Selected class |
| --- | ---: | --- |
| ILBM clown | 696 | `ilbm.datatype` 47.6 |
| Indexed PCX | 8,617 | `pcx.datatype` 39.7 |
| RGB PCX | 21 | `pcx.datatype` 39.7 |
| Targa | 637 | `targa.datatype` 43.1 |
| TIFF little-endian | 637 | `tiff.datatype` 43.2 |
| TIFF big-endian | 637 | `tiff.datatype` 43.2 |

The ILBM, both PCX files, Targa and little-endian TIFF were also opened with MultiView `SCREEN`. Each fixture's full separate-screen capture matched across all three installs. The big-endian TIFF check used the shared screen. The datatype and palette tests retain the saved A1200 68020 profile without an FPU from the original datatype batches. Boot recovered through the recorded reset after blank startup captures. The closed disposable images matched their source inventories. [A1200 profile](view-stock/test.uae) [Original datatype comparison](../image-datatypes/rebuilt/verification.md#multiview-runtime-checks) [Original Targa and TIFF comparison](../additional-image-datatypes/rebuilt/verification.md#multiview-runtime-checks)

For every open, the selected class gained one live reference at the expected version and returned to its prior count on close. All three guests used `picture.datatype` 47.19. The full sampled library names, versions and open counts matched across the three guests during each render. These snapshots establish what was loaded at the check points. The run did not trace individual failed requests. The two stock installations account for both observed palette variants, and the exact cause of the shared-screen palette choice remains unmeasured. [Loaded-library comparisons](view-comparison.json) [Matched caller captures](view-published/indexed.png)

## Follow-up

Keep the [intermittent Voodoo-X alert](../post-migration-pm02/verification.md) open with the runtime dependency hypothesis for a matched lookup trace if the alert returns. Continue the [remediation plan](../../docs/post-migration-remediation-plan.md#pm-03-data-integrity-and-command-results) with the UnADF data-integrity checks. Check the `xfdmaster.library` version and the compressed-input lookup path in the guest.
