# BenchTrash 1.80 pilot on the development install

BenchTrash 1.80 passed the prepare, build and verify workflow against the verified BestClassicWB development install at `5fd9b53`. BenchTrash 1.76 remains the shipped package and iGame 2.6.1 remains staged.

## Reference and replay

- The reference disk is `tmp/baseline/post-parity-icon-followup/test.hdf`, volume `OS3.2`, 8,700 entries, SHA-256 `e8226221cae2b1f6020c2af9663d4152f2a4b048d787c12153c0ef5206c9b587`. The disposable install disk was byte-identical to it before the overlay. [Input hashes](input-checksums.json)
- The replay uses the existing BenchTrash 1.80 [manifest](../../update-candidates/benchtrash-1.80/candidate.json) and pinned local LhA, SHA-256 `d94d771cb9ad6ebb3cfbee2acda69d0bb449b78e0ef5c864009480569205ce1b`.
- Preparation validates the selected package entries from the checked-out catalogue against the reference and binds the proposal to the reference SHA-256 and volume. Build and verify regenerate the full proposal. Verification compares the closed candidate against the entire reference inventory plus the proposed replacements. The stock disk was rejected when substituted for the development reference.
- Two preparations yielded identical JSON, SHA-256 `a8d610ebde902d55658bba9d4ff4e552cbb98649dbfb31edbc3307b12c7519ed`. The two built transports matched by path, contents, protection and comments for all seven entries, with different container hashes. The local fix in `9e22685` adds `--reference` and an explicit reference mismatch message. The legacy `--stock` spelling verified the archived stock pilot against its original proposal. [Proposal](update-diff.json) [Wrong reference test](wrong-reference-after.log) [Stock compatibility](legacy-stock-verification.json)

## Install and cold boot

WinUAE 4.10.1 used the existing AmigaOS 3.2.2.1 A1200 profile with Kickstart 47.111, 68020/68882, 2 MiB Chip RAM and 128 MiB Z3 RAM. The package transport was read-only and non-bootable. The guest ran `Execute BCWB-Package:Install`, displayed completion, and closed. A new process cold-booted the same disk to Workbench with only DH0 mounted. [Install profile](install.uae) [Install completion](install-result.png) [Cold boot profile](cold.uae) [Cold boot](cold-workbench.png)

The complete comparison matched the OS3.2 label and all 8,700 expected entries. The only changes were the contents and sizes of `WBStartup/BenchTrash` and `Locale/Help/english/BenchTrash.guide`. All 8,700 protection masks and comments matched, as did the bytes and timestamps of the 8,037 untouched files, including 671 icons. The startup icon retained its tooltypes, including `MODE=DELETE`, `PROGRESSBAR=ON`, and `DONOTASK=OFF`. [Full comparison](install-verification.json) [Preservation checks](preservation-verification.json)

## Blizzard 1230 IV smoke check

Separate hardfile copies of the development control and verified overlay booted in WinUAE with the saved Blizzard 1230 IV profile, 68030 MMU enabled and the three optional AmigaOS CPU/MMU libraries. Each started BenchTrash and opened the settings from the desktop AppIcon. Both showed Delete All Files, Progress Bar and Confirmation Requester. Settings were closed with Cancel. Each opened the installed English guide and confirmed deletion of the disposable one-file fixture. The closed disks retained `KeepMe` and the fixture drawer icon, lost only `DropMe` and its icon within the fixture, and matched all 8,700 pre-existing entries. The isolated test profiles were closed. The original development hardfile kept its SHA-256 and the separate ViewFonts review process stayed open. [Control settings](blizzard-control-settings.png) [Candidate settings](blizzard-candidate-settings.png) [Control guide](blizzard-control-guide.png) [Candidate guide](blizzard-candidate-guide.png) [Control confirmation](blizzard-control-drop-confirm.png) [Candidate confirmation](blizzard-candidate-drop-confirm.png) [Closed disk checks](blizzard-verification.json)

This pilot exercised a single confirmed file drop, the settings dialog and the English guide. Nested deletion, cancellation of a drop, other trash modes, and hardware behavior still need separate reproductions. [Replay commands](../../../../packages/README.md#prepare-a-candidate-update)
