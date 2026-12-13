# XAD Unix ARJ timestamps on BestClassicWB 2.2.0

**Reproduced on 24 November 2026.** The installed C:xadUnFile and xadmaster.library 12.1 listed and restored both Unix ARJ members with the wrong timestamp. This is the first follow-up because it changes file metadata on a successful extraction, has archived fixtures and controls, and was already observed on 2.1.12. [Original investigation](../post-migration-compatibility/verification.md#voodoo-x-and-xad-arj-timestamps)

## Results

| Installed route | Timestamp for both members | Result |
| --- | --- | --- |
| C:xadUnFile, Unix-host ARJ | 2030-12-19 15:41:12 | Listed and restored the wrong date. Both payloads matched and both commands returned 0. |
| C:xadUnFile, DOS-host ARJ | 2024-01-02 03:04:06 | Listed and restored the expected date, recovered both payloads and returned 0. |
| C:UnARJ, same Unix-host ARJ | 2024-01-02 03:04:06 | Listed and restored the expected date, recovered both payloads and returned 0. |
| C:xadUnFile, known ARC | — | Recovered the expected marker and returned 0. |

Both Unix member headers have host ID 2 and a date word of 0x65937d26. It encodes 2024-01-02 03:04:06 UTC in Unix seconds and decodes to the observed 2030 value when interpreted as a packed DOS date. The host-0 control encodes 2024-01-02 03:04:06 with packed DOS word 0x58221883. The verifier checked the fixture header CRCs and read each extracted file's bytes and modification time directly from the closed native FFS hardfile.

The trial used a checksum-verified disposable copy of the 8,700-entry release reference. The ZIP used to make that reference matches the SHA-256 recorded for the published 2.2.0 ZIP at 2416a57. The [local release gate](../release-gate-pilot/release-check-ebdc87e/runner-temp/bcwb-release-local-auto-release-1/verification.json) also matched the reference to the fresh ZIP install. After closing WinUAE, the only inventory difference excluding modification times was 15 fixture files and drawers added under SYS:ARJCheck. The 8,700 original entries matched by path, type, contents, protection and comments.

## Replay

1. Cold-boot a disposable copy of the [verified reference](../post-parity-icon-followup/test.hdf) in WinUAE 4.10.1 from the saved A1200 AmigaOS 3.2.2.1 profile. This run used Kickstart 47.111, 68020, 68882 and AGA. Point DH0 at the disposable HDF.
2. Mount a read-only Reference: drawer containing the [archived fixtures](../post-migration-compatibility/runtime/media) Unix.arj, DOS.arj, Known.arc and the [guest script](check-arj). Mount a separate writable SmokeResult: drawer for logs.
3. At Workbench, enter Execute Reference:check-arj through Execute Command or the Shell. Wait for SmokeResult:done.txt, then close WinUAE to flush the HDF.
4. To run the [host verifier](verify.py), place test.hdf, media/ and result/ in one scratch directory, copy [inputs.json](result/inputs.json) into result/, and call the verifier from the checkout root with the scratch directory as its argument and the package virtual environment's Python.

The first run produced the expected command logs but missed the completion marker because the script's final line lacked a newline. The recorded run started again on a fresh reference copy and completed. This check covers the installed Shell route on A1200/68020. The Voodoo-X GUI remains a separate runtime check for a future fix. No package candidate was used.

[Verification JSON](result/verification.json) · [Unix listing](result/unix-list.log) · [Unix extraction](result/unix-extract.log) · [DOS extraction](result/dos-extract.log) · [UnARJ extraction](result/unarj-unix-extract.log) · [ARC extraction](result/arc-extract.log) · [Cold boot](workbench.png)
