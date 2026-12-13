# Voodoo-X sequential extraction recheck

**Disposition: Open investigation.** The intermittent alert from Batch 33 did not recur during this recheck. Every run reached the Voodoo-X extraction success message and exported the exact expected bytes. The earlier alert remains recorded as a comparison difference. [Original alert](../legacy-archive-commands/rebuilt/rebuilt-wb-arj-sequence-alert.png) [Original paired findings](../legacy-archive-commands/rebuilt/verification.md)

## Control and method

The published 2.1.12 install and the verified Batch 56 rebuilt install both had the `OS3.2` volume label and the same 8,689 entries by path, entry type, bytes, protection and comments. Each run started a new WinUAE 4.10.1 process with a fresh copy of the corresponding hardfile and an isolated screenshot drawer. The copied Batch 33 A1200 AGA profile uses Kickstart 47.111, a 68020 without an FPU, 2 MiB Chip RAM and 128 MiB Z3 RAM. This retains the original alert test profile. The read-only fixture share used the original checksum-matched ZOO and ARJ archives. [Input parity](control-parity.json) [Profile](rebuilt-sequence-1/stock-sequence.uae) [Input hashes](rebuilt-sequence-1/input-hashes.json)

Each extraction selected the fixture in Workbench, opened it through **Tools > Unarchiver**, then used Voodoo-X **Archive > Extract all**. The guest exported results from RAM and cleared the previous payload before continuing. `Avail` ran after fixture staging and each export. Those samples cover memory between actions. They leave transient allocation during extraction and differences in timing from the original alert unmeasured.

## Results

| Trial | Verified outputs | ARJ status | Evidence |
| --- | --- | --- | --- |
| Stock sequence 1 | 3 of 3 exact | Extracted 2 files | [Validation](stock-sequence-1/validation.json) |
| Rebuilt sequence 1 | 3 of 3 exact | Extracted 2 files | [Validation](rebuilt-sequence-1/validation.json) |
| Rebuilt sequence 2 | 3 of 3 exact | Extracted 2 files | [Validation](rebuilt-sequence-2/validation.json) |
| Stock sequence 2 | 3 of 3 exact | Extracted 2 files | [Validation](stock-sequence-2/validation.json) |
| Stock ARJ only | 2 of 2 exact | Extracted 2 files | [Validation](stock-arj-1/validation.json) |
| Rebuilt ARJ only | 2 of 2 exact | Extracted 2 files | [Validation](rebuilt-arj-1/validation.json) |

All 16 outputs matched by length and SHA-256, including the 1,670-byte marker and 42-byte nested ARJ member. The ARJ status message matched pixel for pixel in the tested region of all six captures. Available Fast RAM at the recorded checkpoints ranged from 130,934,048 to 132,091,216 bytes. In each closed test disk the only changes were the test evidence drawer and Voodoo-X's recent-file preference. The reference disks retained their original hashes. [Status comparison and memory samples](arj-frame-comparison.json) [Successful ARJ capture](rebuilt-sequence-2/stock-sequence-wb-arj-extract.png)

If the alert reappears, capture the preceding launch sequence, guest uptime, memory state and loaded library versions and open counts before resetting. The replay sampled memory and omitted per-call dependency tracing. If a missing library or fallback is suspected, compare the MUI and xadmaster loads, active assigns and failed lookups on matched diagnostic copies. Keep the recovered payloads and compare the same session history on stock. Continue PM-02 with the WBDock and MultiView controls. [Remediation plan](../../docs/post-migration-remediation-plan.md#pm-02-unexplained-comparison-differences)

## Repeat locally

From the repository root, use a new trial number for each build and scenario. Run one guest at a time.

```powershell
$run = 'tmp/baseline/post-migration-pm02'
& "$run/run-trial.ps1" -Build stock -Scenario sequence -Trial 3
& "$run/run-trial.ps1" -Build rebuilt -Scenario sequence -Trial 3
& tmp/package-venv/Scripts/python.exe "$run/collect.py" stock-sequence-3 rebuilt-sequence-3
```
