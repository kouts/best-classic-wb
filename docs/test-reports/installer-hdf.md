# Source-built installer HDF: initial host validation

Built an Amiga FFS installer hardfile with `distribution.py build-hdf` from the checked-out source-only ZIP and package manifests. The image used the long-name filesystem when needed. The disposable image was approximately 45 MiB.

Read the image back with amitools and compared every catalogue payload file against its manifest. All 3,470 files had matching content hashes, protection flags and comments. The image contained 3,856 total files and directories. All 107 existing Python unit tests passed.

This is host-side validation only. The image has not yet been mounted in WinUAE or used to install and boot AmigaOS; icon launch, filesystem compatibility, directory metadata, installer behavior and real hardware remain unverified. The disposable image was removed after the check.

## WinUAE installation and boot

Mounted the source-built HDF read-only in AGA WinUAE, installed onto a disposable copy of an AmigaOS 3.2.2.1 baseline, and booted a copy of the resulting system without the installer HDF. The installation log reported completion, and the cold boot reached Workbench (`workbench.library 47.37`). The test used an unattended copy of the installer with the confirmation prompt removed; it did not test double-click or interactive confirmation.

The first installation revealed incorrect default protection on the two non-payload readme files. The builder was corrected and the installation repeated; those files then matched the retained release reference. Both installed inventories had 8,709 entries. The only remaining reported differences were `S/Startup-sequence` versus `S/Startup-Sequence` and `S/Startup-Sequence.bak`; the two tests used different clean OS disks and the harness modified and restored startup files. The comparison therefore does not prove complete filesystem identity. All 107 Python unit tests passed after the correction. Temporary hardfiles and logs were removed after this report was recorded.
