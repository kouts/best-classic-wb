# Batch 13 verification

CharMap 2.0b, NewMode 3.9 and PowerSnap 2.2a map ten stock-installed files. Seven match three Aminet archives by SHA-256. The three tool icons use SHA-256-checked BCWB inputs. All ten files retain protection mask 2 and an empty comment. The package manifests claim zero drawers and share no paths with earlier packages. [Archive comparison](../archive-comparison.json) [Decoded icons](../icons.txt) [Installed inventory](../../installed-additions.json)

| Installed paths | Source and settings |
| --- | --- |
| `Tools/CharMap`, `Locale/Help/english/CharMap.guide` | Thierry Pierron’s binary embeds v2.0b (16 July 2003). The shipped English 2.0 guide matches the archive member `CharMap/CharMap.guide.uk`. |
| `Tools/CharMap.info` | The checked BCWB tool icon stores its own artwork and position and has no tooltypes. The default `S:CharMap.config` is absent from stock. |
| `Tools/Commodities/NewMode`, `Locale/Help/english/NewMode_E.guide` | Andreas Linnemann’s utility and English guide match `newmode/NewMode` and `newmode/NewMode_E.guide` in `NewMode_V39.lha`. |
| `Tools/Commodities/NewMode.info` | The BCWB icon retains `DONOTWAIT`, `MENUENTRY=NewMode` and the parenthesized example tooltypes. NewMode uses default Left Alt+N and starts with no bundled `ENVARC:NewMode.config`. |
| `Tools/Commodities/PowerSnap`, `L/PowerSnap-handler`, `Locale/Help/english/PowerSnap.doc` | Nico François’s 2.2a release supplies all three files from `PowerSnap/`. The command and handler identify as 37.326 and 37.520, dated 10 February 1994. |
| `Tools/Commodities/PowerSnap.info` | The BCWB icon enables `SMARTSPACE`, `ALLFONTS` and `CX_POPUP=NO` and retains the inactive example tooltypes. |

The local BestWB tree matches all seven archive-backed files. Its three tool icons differ. The PowerPacker 4.0a bonus executable, handler and document also differ from stock. The stock installer copies all ten paths through the common payload operation. Both commodities are installed for manual launch. PowerSnap loads its `L:` segment at runtime. The installed paths provide no separate PowerSnap DOSDriver or saved settings file. [CharMap archive](https://aminet.net/text/font/CharMap.lha) [NewMode archive](https://aminet.net/util/cdity/NewMode_V39.lha) [PowerSnap archive](https://aminet.net/util/cdity/PowerSnap22a.lha)

## Fresh installation

`fetch-pinned` verified the shared archive cache. Each manifest verified on its transport hardfile and the stock reference. The full rebuild matched all 3,459 published files, with 1,743 catalogue mappings. The exact build output was mounted read-only as `Reference:BCWB.zip`, with SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. A rebuild from the committed manifests reproduced the mounted ZIP and source ledger by SHA-256. [Archive check](../archive-check.log) [Package checks](package-check.log) [Build log](build.log) [Source ledger](media/BCWB.sources.json) [Final build log](final-check/build.log)

WinUAE 4.10.1 booted a byte-identical disposable copy of vanilla AmigaOS 3.2.2.1. The guest ran `Execute Reference:Install`, accepted the stock installer prompt and rebooted into Workbench. After WinUAE closed, the stock `OS3.2` label and all 8,689 filesystem entries matched by path, type, content, protection mask and comment. The report traces 3,813 added or changed paths with zero unattributed entries. The comparison excludes modification times, as in prior batches. All ten paths reverified on the rebooted hardfile. Coverage is 36 catalogue entries, 1,743 files and 205 drawers with zero ownership overlaps. [Install profile](install.uae) [Installer completion](install-complete.png) [Rebooted Workbench](rebooted-workbench.png) [Parity report](installed-parity.json) [Installed package checks](installed-package-check.log) [Coverage](../../package-coverage.json)

## Runtime checks

The rebuilt smoke hardfile is a copy of the verified install. The stock smoke hardfile is a copy of the stock baseline. Both ran on the shared A1200 68020 NoFPU profile with guest networking disabled. `WBLoad` supplied the Workbench startup messages and the shipped icons. Guest Shell logs and reported versions matched byte for byte. [Rebuilt profile](smoke.uae) [Stock profile](stock-smoke.uae) [Guest scripts](smoke-media/) [Rebuilt guest logs](smoke-results/smoke/) [Stock guest logs](smoke-results/stock-smoke/)

| Entry point | Observed on both stock and rebuilt |
| --- | --- |
| CharMap through Workbench | `WBLoad` opened the character table with the `helvetica.font` screen font. The keyboard selected and inserted `a`. After copying and clearing the string field, Paste restored `a` from clipboard unit 0. [Rebuilt paste](smoke-charmap-clipboard-restored.png) [Stock paste](stock-smoke-charmap-clipboard-restored.png) |
| NewMode through Workbench | First launch displayed `Can't open config file!`. After acknowledging it, Left Alt+N opened the NewMode 3.9 window with an empty object list and `new screens` selected. Exchange listed NewMode. The guide documents the first-run warning. The smoke run did not save a configuration. [Rebuilt requester](smoke-newmode-first.png) [Stock requester](stock-smoke-newmode-first.png) [Rebuilt hotkey](smoke-newmode-hotkey.png) [Stock hotkey](stock-smoke-newmode-hotkey.png) |
| PowerSnap through Workbench | `WBLoad` returned 0. Both copies listed PowerSnap 2.2a as active in Exchange. The settings window stayed closed after Control+Left Alt+P and Exchange’s Show Interface. [Rebuilt Exchange](smoke-exchange-powersnap.png) [Rebuilt Show Interface](smoke-powersnap-show.png) [Stock Exchange](stock-smoke-powersnap-selection.png) [Stock Show Interface](stock-smoke-powersnap-show-result.png) |
| Direct Shell commands | CharMap, NewMode and PowerSnap all printed `file is not executable` and returned 10. [Rebuilt output](smoke-shell.png) [Stock output](stock-smoke-shell.png) |

On a separate rebuilt diagnostic hardfile, the guest ran `Protect SYS:Tools/Commodities/PowerSnap +e`. Control+Left Alt+P then opened the PowerSnap 2.2a settings with All Fonts and Smart Space selected. The disk comparison shows the executable protection mask changing from 2 to 0 as the only difference on that copy. The stock and rebuilt smoke copies match their input images in every compared field. [Diagnostic profile](powersnap-diagnostic.uae) [Protection command result](smoke-results/powersnap-diagnostic/protect.txt) [Diagnostic settings](powersnap-diagnostic-hotkey.png) [Diagnostic disk comparison](powersnap-diagnostic-disk-diff.json) [Rebuilt smoke disk comparison](smoke-disk-diff.json) [Stock smoke disk comparison](stock-smoke-disk-diff.json)

Screen promotion, PowerSnap text capture and paste, and Help navigation were outside the verified smoke scope. [Stock issue log](../../../docs/post-migration-issues.md)

To repeat, build and verify `charmap`, `newmode` and `powersnap` using the shared archive cache. Build the full ZIP and place it at the read-only path from the install profile. Use a new vanilla hardfile copy, run `Execute Reference:Install`, answer Y, reboot and close WinUAE before comparing. On disposable smoke copies, use Workbench Execute to run `Reference:ShellChecks`, `Reference:OpenCharMap`, `Reference:OpenNewMode` and `Reference:OpenCommodities` via `Execute`. Check the guest output, windows, shortcut behavior and Exchange state. [Build commands](../../../../packages/README.md) [Run inputs and hashes](run-inputs.json)

