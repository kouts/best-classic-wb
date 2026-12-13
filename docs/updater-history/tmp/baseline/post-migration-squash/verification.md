# Local BestClassicWB checkpoints

| Branch | Checkpoint | Parent | Pre-squash backup |
| --- | --- | --- | --- |
| `rearchitecture/v2.1.12-baseline` | `de3f38d` | `8bd2da6` | `backup/rearchitecture-v2.1.12-baseline-pre-squash` at `354863a` |
| `rearchitecture/post-migration` | `bdff168` | `de3f38d` | `backup/rearchitecture-post-migration-pre-squash` at `6d72ba8` |

The baseline collapsed 59 commits. Remediation collapsed 39 commits. Each checkpoint has the same Git tree ID as its backup. The two backup branches retain the commit references used in the migration and remediation evidence. Both checkpoints and backups are local. [Tree IDs](verification.json)

## Fresh development install

The local development ZIP rebuilt from `bdff168` using the pinned source archives and the existing LZX 0.1.5 tool. Compared with the prior fully rebuilt NewMeter ZIP, the sole member change is the approved Expansion NewMeter icon. The fresh WinUAE 4.10.1 install started from a SHA-256-verified copy of the vanilla AmigaOS 3.2.2.1 hardfile on the existing offline A1200 profile. [Build log](build.log) [Install confirmation](confirm.png)

The guest UnZip returned its previously recorded timezone warning. The installer drew its completion message and exited before the wrapper's status command. A separate cold process reached Workbench with the installer media detached and the NewMeter Idle Task present. The closed OS3.2 disk matched all 8,698 expected entries by literal path, type, contents, size, protection, and comments. The Expansion icon matched the ZIP and its allocation bitmap entries were in use. [Installer completion](installer-complete.png) [Cold boot](rebooted-workbench.png) [Full verification](verification.json)
