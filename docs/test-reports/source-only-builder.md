# Source-only distribution builder

## Build and automated checks

On the `work/upcoming` worktree, `distribution.py build --output ...` built the current ZIP using checked-out `src` files and package manifests, without the 2.1.12 ZIP or archive cache. It verified all 3,470 package-owned payload files against the catalogue and produced 3,479 files in total. The ZIP SHA-256 was `7fbfaa5aaef815d36bc814c6f1666fba7e3e9679fff4e70d8c0ab43b2779f367`. All 107 Python unit tests passed.

A host-side comparison against the previously built distribution (SHA-256 `504cb44a76ed97d70c021be35bcb2805ba4ef811a4ba8edb5db2346ebd2e2be2`) found identical payload bytes, file and directory ZIP host/attribute fields, and names. The new archive additionally contains the declared empty `Storage/DataTypes/` directory; its generated installer includes a command to ensure the directory exists. The installer is therefore the only changed file. ZIP compression and timestamps are not identical; source-only entries use a deterministic 1980 timestamp.

## AGA WinUAE fresh-install comparison

Using AmigaOS 3.2.2.1 and AGA WinUAE, installed the new ZIP and the previous ZIP separately onto disposable copies of the same clean OS hardfile, using the included Amiga UnZip and the unattended installer harness. Both installers reported completion. Comparing installed volume names and all 8,709 filesystem entries showed no added, removed or changed paths. The comparison covers file contents, types, protection flags and comments; it does not compare modification timestamps.

A copy of the new install subsequently booted to Workbench, reporting `workbench.library 47.37`. The guest task list included Workbench, FBlit and TitleShadow. This was an unattended test, not a hands-on application, icon-launched installer, non-UnZip unpacker or real-hardware test. Temporary ZIPs, disks and logs created for this validation were removed after recording the results.

## Mount folder rebuild script

Ran `tmp/scripts/rebuild-winuae-mount` from the `work/upcoming` worktree. It built the source-only ZIP successfully, replaced the ZIP in the shared mount folder and removed its temporary build directory. This check did not run the Amiga unpacking or installer script.
