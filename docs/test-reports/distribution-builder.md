# Distribution builder validation

The source-based builder produced a ZIP and an Amiga installer HDF without the 2.1.12 ZIP or archive cache. It verified all 3,470 package-owned payload files against their manifests. All 107 Python unit tests passed.

For the ZIP, a host comparison with the previous build found matching payload contents, names, and Amiga file and directory attributes. The new archive adds the declared empty `Storage/DataTypes/` directory and changes the generated installer to ensure it exists. ZIP timestamps and compression differ; the new build uses a fixed 1980 timestamp. Separate unattended AGA WinUAE installs of the old and new ZIPs onto copies of the same clean AmigaOS 3.2.2.1 disk matched across all 8,709 filesystem entries for contents, types, protection flags and comments. The new installation booted to Workbench.

For the HDF, amitools readback confirmed the contents, protection flags and comments of all 3,470 payload files. An unattended AGA WinUAE installation from the HDF completed and booted to Workbench. After correcting the protection flags on two readme files, the installed inventory had 8,709 entries, matching the retained release reference in count. The comparison still showed startup-file differences; the tests used different clean OS disks and modified startup files through the harness, so full filesystem identity was not established.

These comparisons do not cover modification times. Interactive installer confirmation, icon launch, other unpackers, application behavior and real hardware remain unverified. The local mount-folder rebuild script was also run successfully; temporary validation disks and builds were removed.
