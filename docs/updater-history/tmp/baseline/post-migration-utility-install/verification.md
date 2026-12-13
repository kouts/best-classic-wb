# PM-04 utility Shell and Workbench checks

The candidate enabled execute permission on the five installed commands. Each route ran on a disposable copy of the preceding development build in WinUAE 4.10.1 with the A1200 68020 profile, Kickstart 47.111 and no FPU. The original issue log records the direct Shell failures on both stock and rebuilt disks. [Original issue log](../../docs/post-migration-issues.md#execute-permission)

## fixiff

The installed `C:fixiff` repaired the read-only, two-plane ILBM fixture from Shell and returned 0. The output corrected the FORM length from 2,652 to 2,620. Only the four-byte FORM length field changed in the 2,628-byte input, and the repaired file matches the independently established SHA-256. [Shell log](../pm04-dopus-routes/utility-cli/result/fixiff.txt) [Repaired ILBM](../pm04-dopus-routes/utility-cli/result/repaired.iff) [Batch 16 control](../additional-image-datatypes/rebuilt/fixiff-results.json)

## ABackup

The installed 5.22 command used its normal Shell backup and restore arguments and returned 0 for each. The 3,072-byte RAM archive restored two 81-byte inputs byte-for-byte, and the guest listing confirmed the original Amiga file comment. WBLoad separately opened the shipped ABackup main window. [Backup and restore log](../pm04-dopus-routes/utility-cli/result/abackup.txt) [Workbench main window](../pm04-dopus-routes/utility-cli/launched.png)

## SetTDDelay

The installed command queried emulated DF0 and returned 0. The probe changed the step delay from 3,000 to 3,001 microseconds, read it back, and restored 3,000. The settle and calibrate values stayed at 15,000 and 4,000. These changes applied to the emulated drive state. [Status log](../pm04-dopus-routes/utility-cli/result/settd-status.txt) [Before](../pm04-dopus-routes/utility-cli/result/settd-before.txt) [Readback](../pm04-dopus-routes/utility-cli/result/settd-after.txt) [Restored](../pm04-dopus-routes/utility-cli/result/settd-restored.txt)

## FileX

The installed default 68020 executable opened from Shell and through WBLoad. In each guest, the FILEX port read the four-byte fixture, changed the second byte from B to Z and saved a separate output. Both outputs matched `AZCD` exactly and the scripts returned 0. [Shell window](../pm04-dopus-routes/utility-filex/launched.png) [Shell log](../pm04-dopus-routes/utility-filex/result/filex.txt) [Workbench log](../pm04-dopus-routes/utility-filex-workbench/result/filex.txt)

## SimpleFind

The installed command used the documented headless Shell mode to search a two-file RAM fixture. It reported exactly one match, `RAM Disk:Batch19/target.txt`, and returned 0. WBLoad separately opened the search window. The configured Start Search button returned the same single match, confirmed via ARexx. The exploratory Shell probe expected an ARexx port from a GUI, which the default headless mode does not start. The profile, help and logo path issues remain in PM-05. [Shell result](../pm04-dopus-routes/utility-simplefind-retry/result/find-shell.txt) [Workbench search](../pm04-dopus-routes/utility-simplefind-workbench/results.png) [Workbench result](../pm04-dopus-routes/utility-simplefind-workbench/result/find-results.txt) [Closed runtime inventory](trial-verification.json)

## Fresh development installation

The normal installer ran from a locally built ZIP on a verified copy of vanilla AmigaOS 3.2.2.1 using the A1200 68020/68882 reference profile. A new WinUAE process reached Workbench with the installer media detached. The closed OS3.2 volume matched all 8,689 expected paths, entry types, file bytes, Amiga protection masks and comments. The expected delta from the preceding development build was five execute permissions. The only changed ZIP member was the installer.

The runtime trial using SimpleFind's Workbench path created the same empty `Programs/SimpleFind/Indexfiles` drawer as the earlier stock trials. The other runtime disks matched the permission candidate in the compared fields. [Installer completion](completion-check.png) [Cold Workbench](rebooted-workbench.png) [Full inventory and fixture comparison](install-verification.json)

Local commit `c25cb9d`.
