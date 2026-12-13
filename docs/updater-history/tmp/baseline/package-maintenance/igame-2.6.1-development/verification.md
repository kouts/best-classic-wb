# iGame 2.6.1 dock launch on the development install

The shipped iGame 2.4.6 dock launch was repaired in `0809d0b`. The verified `5fd9b53` development disk retains protection mask 0 on `Programs/iGame/iGame`, which allows execution. The original 2.6.1 stock fixture would replace it with mask 2, which disables execution. [Shipped launch repair](../../post-parity-wbdock-launches/verification.md) [Original manifest on the development disk](stock-manifest-on-development.json)

The development-specific candidate carries forward mask 0 for that one file. It uses the original pinned archive and candidate mappings. The original staged manifest and stock proposal are retained for stock replay. [Corrected development manifest](candidate.json) [Development proposal](update-diff.json)

WinUAE 4.10.1 installed the overlay on a copy of the verified development disk using the AmigaOS 3.2.2.1 A1200 profile. A separate cold boot from DH0 alone reached Workbench. Full verification matched the OS3.2 label and all 8,703 paths. The proposal and actual result had 13 replacements, two added files, one added drawer and no removals. The replacements retained their protection and comments. The BCWB icons, iGame settings, MUI configuration and game list matched the reference. [Installation completion](install-result.png) [Cold boot](cold-workbench.png) [Closed install verification](install-verification.json)

## Blizzard 1230 IV comparison

Two separate copies of the verified 2.6.1 installation used the same A1200 Blizzard 1230 IV profile with 68030 MMU, 64 MiB accelerator RAM and the optional AmigaOS CPU/MMU libraries. The pre-boot inventory comparison showed identical paths, contents, and comments and exactly one protection difference. The launch probe clicked the actual iGame WBDock button after a cold boot.

- Mask 2 reproduced the block. The iGame tooltip appeared and the click produced no iGame process or window. [Tooltip](dock-mask-2-hover.png) [After click](dock-mask-2-after.png) [Task result](dock-mask-2-result.json)
- Mask 0 opened the iGame 2.6.1 window and created the iGame process. [Tooltip](dock-mask-0-hover.png) [After click](dock-mask-0-after.png) [Task result](dock-mask-0-result.json)
- The input diff records the same 72,800-byte binary SHA-256 on both copies. The verified reference and candidate hardfiles kept their checksums. The existing ViewFonts review process stayed open. [Runtime input diff](dock-input-diff.json) [Disposable disk setup](prepare-dock.py) [Dock click probe](run-dock.ps1)

The fixed manifest remains a staged candidate. A populated-library scan, save, reopen and WHDLoad launch still need separate testing before any adoption decision.
