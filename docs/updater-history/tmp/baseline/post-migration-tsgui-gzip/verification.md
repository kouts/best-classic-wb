# PM-07 TSgui GZIP floppy round trip

The WinUAE 4.10.1 trial used the existing offline A1200 profile and a disposable copy of the verified AmigaOS 3.2.2.1 development install. The current NewMeter icon was applied so the trial matches the development files at 6d72ba8. The closed OS3.2 hardfile matched all 8,698 expected paths, entry types, contents, protection masks and comments after the test. [Inventory and hashes](verification.json)

## Shell compression and restore

Installed TSgui 2.6 beta 22 read the known B20SRC floppy from DF0 with GZIP and returned 0. The ADZ was 1,139 bytes. Installed gzip tested the archive and decoded it with return code 0. Its output and an independent Python gzip decode both matched the 901,120-byte source image byte for byte. The guest used the installed 68020 ixemul.library 48.0. [Versions](runtime/tsgui/result/versions.log) [TSgui compression](runtime/tsgui/result/compress.log) [Native GZIP check](runtime/tsgui/result/gzip-check.log)

TSgui restored the ADZ to the disposable DF1 with GZIP VERIFY and returned 0. A separate raw TSgui read of DF1 returned 0. The exported ADF and the closed DF1 backing file matched the original 901,120 bytes by SHA-256 and direct comparison. The DF0 backing copy had the host read-only attribute and its hash stayed constant. The software write-protection query reported false in WinUAE. Every restore and verify write targeted DF1. [Mounts](runtime/tsgui/floppy-mounts.log) [Restore log](runtime/tsgui/result/write.log) [Raw readback](runtime/tsgui/result/readback.log)

This check covers the shipped Shell path for one standard double-density image. The GUI compression controls and physical media remain separate coverage.
