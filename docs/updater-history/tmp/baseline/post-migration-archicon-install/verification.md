# PM-04 Zip, UnTAR, ProcessIcon and CopyIcon launch paths

The batch clears the execute-disable bit for four installed files. The earlier paired checks reproduced mask 2 on both stock and migrated installs. Runtime checks used a disposable copy of the preceding development image with those four permissions applied. The Workbench and Directory Opus trials used WinUAE 4.10.1 with the A1200 AGA 68020 profile, Kickstart 47.111, 2 MiB Chip RAM, 128 MiB Z3 RAM and no FPU.

## Zip

The installed Shell command created an archive containing the 2,112-byte fixture. Zip and UnZip both returned 0, and the extracted ZIP member matched the source. Directory Opus's ZIP button prompted for a filename and wrote SYS:PMZip/Created.zip. The archive had a single Marker.bin member with the same exact content. [Shell log](../pm04-dopus-routes/archicon-shell/result/zip.txt) [Directory Opus result](../pm04-dopus-routes/archicon-dopus/zip-created.png)

## UnTAR

The installed Shell command listed and extracted the same six files from both plain and gzip-wrapped TAR archives, with all four commands returning 0. Both listings showed the corrected 1970 and 1977 dates and four later controls. All twelve extracted payloads matched the archive members. Pre-1978 extracted filesystem datestamps remain open. [Plain TAR list](../pm04-dopus-routes/archicon-shell/result/untar-list.txt) [Gzip TAR list](../pm04-dopus-routes/archicon-shell/result/untar-gzip-list.txt) [Extraction](../pm04-dopus-routes/archicon-shell/result/untar-extract.txt)

## ProcessIcon

Shell VIEW reported the project icon's type, tooltypes, default tool and stack. The viewed file stayed byte-identical. The Shell metadata copy applied the source tooltypes, default tool and stack while retaining the destination project type, position and images. Directory Opus's Icon Info opened its output window and displayed the target drawer's icon metadata. [Shell VIEW](../pm04-dopus-routes/archicon-shell/result/processicon-view.txt) [Directory Opus Icon Info](../pm04-dopus-routes/archicon-dopus/icon-info.png)

## CopyIcon

The installed Shell command returned 0 and copied both planar images. The destination retained B40=DEST and (MODE=keep), along with its type, position, stack and default tool. WBLoad separately opened the shipped CopyIcon window. The legacy ToolWindow fixture remains deferred pending reproduction with a normal icon. [Shell result](../pm04-dopus-routes/archicon-shell/result/icons.txt) [Workbench window](../pm04-dopus-routes/archicon-shell/copyicon-workbench.png)

## Fresh development installation

The catalogue and normal ZIP installer now enable all four paths. A fresh copy of the vanilla 3.2.2.1 hardfile installed the development ZIP in WinUAE 4.10.1 and cold-booted to Workbench with the reference media detached. This profile used the 68020 and 68882 configuration.

The closed OS3.2 hardfile matched all 8,689 expected paths, bytes, protection masks and comments. The four execute bits account for the entire inventory delta. The protection-only trial preserved the four files' native datestamps. The ZIP installer assigned fresh dates during the new install, consistent with the earlier stock repeat. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and date comparison](install-verification.json) [Stock repeat](../repeat-stock/comparison.json)
