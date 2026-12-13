# Archive runtime, optional datatypes and NewMeter

The development ZIP built from offline cached inputs. The installer ran on the validated AmigaOS 3.2.2.1 hardfile with the existing A1200 profile in WinUAE 4.10.1. The cold boot reached Workbench with the installer media removed. The closed OS3.2 disk matched all 8,698 expected entries by case, kind, bytes, protection and comments. The differences were the library addition, the DOpus CFG and the two execute permissions. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime report](install-verification.json)

## ixemul and RAR

Local commit `a8ff2de` pins the Aminet ixemul 48.0 archive and its 68020 non-FPU member. The local development build takes the library from that archive and installs it at LIBS:ixemul.library. The tracked copy matches the archive member. The installer enables C:gzip and C:unrar. Four existing RAR filetype actions that invoke UnRAR receive 180,000 bytes of stack. The existing CFG, including the customized FF0 action, serves as the patch input. [RAR CFG field map](rar-stack-fields.json)

The fresh install's Shell commands listed, tested and extracted the RAR and tested and decoded the GZIP with return code 0. Directory Opus Arc Ext ran both installed commands and returned to the file panes. RAR extracted the exact 2,112-byte marker and left its archive in place. GZIP recovered the exact 1,670-byte marker and removed the disposable compressed input according to the existing action. The closed runtime disk matched the cold install outside the fixture drawer. [Installed library](runtime/installed/result/ixemul-file.log) [RAR Shell](runtime/installed/result/rar-shell.log) [GZIP Shell](runtime/installed/result/gzip-shell.log) [RAR Arc Ext](runtime/installed/RAR-return.png) [GZIP Arc Ext](runtime/installed/GZ-return.png)

## Optional datatype classes

Local documentation commit `3f97d2b` records the separate author packages. All six descriptors registered on the existing installation. Their four class binaries were available in the pinned author archives. Those archives require their copyright notices and all parts to accompany redistribution.

A disposable install with the four classes displayed the publisher's normal FAXX and SuperView SVG fixtures and the native BMP control. The publisher's LJPG file returned 20 with JFIF present. It displayed and returned 0 on a separate cold clone using the same class and sample after removing the competing JFIF descriptor. akNAIL opened via Exec OpenLibrary. Decoding still needs an ImageFX thumbnail. Only diagnostic clones were changed. [Before class installation](runtime/datatypes/result/classes-before.log) [Class versions](runtime/datatypes/result/classes-after.log) [FAXX](runtime/datatypes/Fax.faxx-view.png) [SuperView SVG](runtime/datatypes/Vector.svg-view.png) [BMP](runtime/datatypes/Swatch.bmp-view.png) [LJPG with JFIF](runtime/datatypes/result/Lossless.ljpg.log) [Isolated LJPG](runtime/datatypes-isolated/ljpg-view.png) [akNAIL load](runtime/datatypes-isolated/result/nail.log)

## NewMeter

Local documentation commit `8ffe57c` records the CPU gauge diagnostic. The same saved A1200 profile and startup settings were used for each trial, with one controlled variation per clone. A bounded 16-second guest CPU task at priority -5 ran between the idle and recovery captures and returned 0.

| Startup trial | Idle | Load | Recovered |
| --- | ---: | ---: | ---: |
| 1.431 with shipped IDLETASK | 100% | 100% | 100% |
| 1.431 with IDLETASK disabled | 60% | 100% | 60% |
| Publisher 1.466 with shipped IDLETASK | 0% | 100% | 0% |

The isolated 1.466 startup executable passed using the existing icon. The local development distribution still uses 1.431. The candidate review records the exact archive and member hashes and proposed changes to both installed executable copies. Its alternate expansion launch and a fresh install are follow-up checks if adopted. [Stock idle](runtime/meter-stock/idle.png) [1.431 without IDLETASK](runtime/meter-noidle/idle.png) [1.466 idle](runtime/meter-candidate/idle.png) [1.466 loaded](runtime/meter-candidate/loaded.png) [1.466 recovered](runtime/meter-candidate/recovered.png) [Adoption review](newmeter-adoption-review.json)
