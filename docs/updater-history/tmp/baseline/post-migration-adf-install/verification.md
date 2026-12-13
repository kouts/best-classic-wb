# PM-04 TSgui, TransADF and UnADF launch paths

The three installed launchers were execute-enabled on a disposable copy of the preceding development build. Runtime trials used WinUAE 4.10.1 with the A1200 68020 profile, Kickstart 47.111 and no FPU. The retained B20SRC image was mounted read-only in DF0. Disk writes targeted a separate disposable DF1. [Original paired checks](../disk-images/rebuilt/verification.md#smoke-checks)

## TSgui

The installed command read DF0 from Shell and returned 0. Its 901,120-byte ADF matched the source by SHA-256. WBLoad separately opened the shipped TrackSaver GUI 2.6 beta 22 with DF0 visible. [Shell proof](../pm04-dopus-routes/adf-shell/result/tsgui.txt) [Workbench window](../pm04-dopus-routes/adf-shell/tsgui-workbench.png)

## TransADF

The installed command read DF0 from Shell and returned 0. The output matched the full source image. [Shell proof](../pm04-dopus-routes/adf-shell/result/transadf.txt)

## UnADF

The installed development binary listed the raw FFS image and reported the 82-byte file. It extracted a file of exactly that length beneath the original volume name `B20SRC`. Both calls returned 0. The first export check looked one directory too high. The follow-up replay exported the file from its volume drawer. Direct gzip input and failure status remain open. [Shell listing](../pm04-dopus-routes/adf-shell/result/unadf-list.txt) [Shell extraction](../pm04-dopus-routes/adf-shell/result/unadf-extract.txt)

## Configured Directory Opus actions

| Action | Configured route | Observed result |
| --- | --- | --- |
| Read on ADF | `UnADF {f} LIST` | Listed the full FFS image and its 82-byte file. |
| ADF→HD | `UnADF {f} DEST {d}` | Extracted under `SYS:PM04d/Out/B20SRC`. |
| Arc Ext on ADF | `TRANSADF DRIVE {RsEnter device name:DF0:} FILE {f} WRITE` | The default requester showed DF0. The trial selected DF1 and matched every byte of the written image against the source after WinUAE closed. |
| Disk Arc | `%SYS:Programs/TSgui/TSgui` | Opened the TrackSaver GUI through the configured Workbench launch. |

[Source and destination panes](../pm04-dopus-routes/adf-dopus/adf-panes.png) [UnADF listing](../pm04-dopus-routes/adf-dopus/unadf-list.png) [UnADF extraction](../pm04-dopus-routes/adf-dopus/unadf-extract.png) [Device prompt](../pm04-dopus-routes/adf-dopus/transadf-device-prompt.png) [DF1 write](../pm04-dopus-routes/adf-dopus/transadf-writing.png) [TSgui from Disk Arc](../pm04-dopus-routes/adf-dopus/tsgui-disk-arc.png)

The replayed Shell extraction and the Directory Opus extraction both matched the source's exact 82 bytes. The native Directory Opus output also matched its protection mask and comment. The closed test hardfile changed only the dedicated fixture drawer and its files. [Shell extraction replay](../pm04-dopus-routes/adf-unadf-export/result/unadf-extract.txt) [Closed runtime inventory and byte checks](trial-verification.json)

## Fresh development installation

The normal installer ran from a locally built ZIP on a verified copy of vanilla AmigaOS 3.2.2.1 using the A1200 68020/68882 reference profile. A new WinUAE process reached Workbench with the installer media detached. The closed OS3.2 volume matched all 8,689 expected paths, entry types, file bytes, Amiga protection masks and comments. The expected delta from the preceding development build was three execute permissions. The only changed ZIP member was the installer. [Installer completion](completion-check.png) [Cold Workbench](rebooted-workbench.png) [Full inventory and fixture comparison](install-verification.json)

Local commit `6febbfc`.
