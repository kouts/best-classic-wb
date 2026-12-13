# PM-03 and PM-04 next five findings

These checks continue from the verified 2.1.12 baseline. Clean-context Luna agents reviewed the saved ARJ and HackProPack evidence. The Zip and Directory Opus trials used fresh disposable AmigaOS 3.2.2.1 hardfiles in WinUAE 4.10.1.

## ARJ member and archive dates

**Cause isolated.** The Batch 33 archive marks its main and member headers as Unix host OS 2. Its member timestamp word `0x65937d26` represents 2024-01-02 03:04:06 UTC. The same word decoded as a packed DOS date is 2030-12-19 15:41:12, exactly what the paired UnARJ `l` logs and Voodoo-X's Thursday 19-Dec-30 display show. The archive timestamp word likewise decodes to 2033-07-31 20:16:58 under DOS interpretation, matching the guest. The raw headers and CRCs were independently checked. The host ARJ listing used a local clock two hours ahead of UTC. [Timestamp reconciliation](arj-date-reconciliation.json) [Stock UnARJ listing](../legacy-archive-commands/rebuilt/stock-guest-output/diagnostic/native.log) [Rebuilt UnARJ listing](../legacy-archive-commands/rebuilt/rebuilt-guest-output/diagnostic/native.log) [Stock Voodoo-X listing](../legacy-archive-commands/rebuilt/stock-wb-arj-list.png)

Both readers recovered the expected archived payloads. Treat this as a timestamp compatibility defect in both guest routes. Any package-level fix needs Unix and DOS writer controls and should verify both displayed and extracted dates. [Payload verification](../legacy-archive-commands/rebuilt/smoke-validation.json)

## Exploratory Zip stall

**Harness corrected.** The original command sequence stalled on stock and rebuild before the marker immediately preceding archive creation. A narrower replay wrote the before-version marker and stopped inside `Zip -v` when output was redirected. The guest displayed `adding: -`, consistent with Zip entering its stdin mode. Leaving the output at the console completed the same version query and the original archive-create command. Skipping the query also worked with quiet mode or redirection on the archive-create command. [Before-version marker](zip-version-probe/result/before-version.txt) [Stalled console](zip-version-probe/end.png) [Completed console version query](zip-console-probe/result/after-version.txt) [Fixture verification](zip-validation.json)

Each successful archive contains one DEFLATE member with all 2,112 marker bytes verified by Python and a clean ZIP CRC. Keep the Zip 2.2 version query on the console in future smoke scripts. Capture the archive-create return and validate its output afterward. [Isolated test scripts](media/zip-console-version)

## HackProPack result code

**Verified that report text distinguishes outcomes.** The saved stock and rebuilt logs agree. The controlled match and miss both returned 0 and printed different outcomes. The unrelated input returned 10. The installed caller trace found a direct Shell route and no BCWB startup, Directory Opus, icon or preference dispatch that uses this status. Retain the current CLI behavior and check reported outcomes alongside the exit code in diagnostics. [Batch 34 paired verification](../archive-and-compression-helpers/rebuilt/verification.md#separate-ram-diagnostics) [Installed caller trace](../archive-and-compression-helpers/caller-trace.md)

## Directory Opus from WBDock

**Fixed and verified in a local candidate.** On the stock control, clicking the second WBDock item selected DirectoryOpus and left Workbench visible. After returning focus to Workbench, the existing WBLoad route opened Directory Opus. The same dock click opened `DOPUS.1` with the customized two-pane layout and button bank on the cold-booted candidate. [Stock dock control](dock-stock-repeat/dock-launch.png) [Stock WBLoad](dock-stock-repeat/stock-wbload.png) [Candidate WBDock launch](dock-candidate/dock-launch.png)

The read-only transport changes only the execute-protection bits of `Programs/DOpus/DirectoryOpus` and `Programs/DOpus/c/DOpusRT` from mask 2 to 0. After an install, flush and cold boot with the transport detached, all 8,689 paths, bytes, comments and protection masks matched the expected inventory. The shipped Directory Opus configuration retains its verified hash. [Candidate diff](dopus-candidate/update-diff.json) [Full inventory check](dopus-candidate/install-verification.json)

## Directory Opus DOpusRT actions

**Dispatcher fix verified.** AntiVirus started the `VirusZ_III` process through the shipped button on the two-bit candidate. The original automated check missed the `_III` suffix, while the screenshot and live task list both show the application. The evidence validator checks its actual task name. [AntiVirus capture](dock-candidate/antivirus.png) [Live tasks](dock-candidate/antivirus-tasks.txt)

Separate disposable runs enabled only the called command for the next positive controls. Icon Info reached ProcessIcon and displayed the requested drawer metadata. The Archive bank ZIP button created `PMZip/Created.zip` with the exact 2,112-byte fixture and a passing ZIP integrity check. Those downstream execute bits were diagnostic changes on the copies. The candidate transport contains just the two Directory Opus changes. [Icon Info output](dock-diagnostic/icon-info.png) [Archive bank ZIP output](dock-zip/zip-created.png) [Runtime and disk verification](dopus-runtime-verification.json)

The ADF, Raw Read and archive extraction actions have further downstream checks. Take them from the real Directory Opus routes with their required execute flags and library dependencies. Use the already verified rawread candidate for the naming test. [PM-04 plan](../../docs/post-migration-remediation-plan.md#pm-04-shipped-launch-paths-and-execute-protection)

## Local tooling

Candidate preparation raised a KeyError because the Directory Opus manifest omits the optional `runtimeDependencies` list. Local commit `354863a` makes an omitted list empty at comparison time. Directory Opus prepared, built and verified using the normal candidate commands. The iGame candidate with declared dependencies also prepared successfully. [iGame regression check](igame-preparer-regression.json)
