# Batch 31 ownership and caller trace

The stock installer copies all six package files from its BCWB_Files tree. It has no Zip, UnZip or UnRAR-specific protection or startup step. Each mapped file has mask 2, which denies execute permission, and an empty Amiga comment. C, Locale, Locale/Help and Locale/Help/english are shared drawers. Each has mask 0 and an empty comment. The installed readme uses its literal 34-character filename. There are no command icons or sibling help icons for this batch. [Stock HDF and archive comparison](archive-comparison.json) [Stock installer](../../../src/BestClassicWB/BCWB)

| Installed caller or related path | Ownership and target |
| --- | --- |
| Directory Opus Archive bank | The existing Programs/DOpus/s/DirectoryOpus.CFG config owns the ZIP button and selected-name variant. It calls `ZIP -r "{d}{RsEnter ZIP archive name}" {O}` and `ZIP -r "{d}{ou}" {o}`. The Directory Opus package also owns Programs/DOpus/c/DOpusRT. |
| Directory Opus ZIP filetype | The same CFG invokes `UnZIP {f}`, `Unzip -t {f}` or `UnZIP -l -v {f}`. The separately owned DirectoryOpus.CLA includes the ZIP class. |
| Directory Opus RAR filetype | The CFG invokes `UnRAR x {f}`, `UnRAR t {f}` or `UnRAR v {f}`. The RAR action resides in the active CFG. |
| Workbench ZIP default | Prefs/Env-Archive/Sys/def_zip.info belongs to the shared Workbench icon payload and sets the default tool to SYS:Programs/Voodoo-X/Voodoo-X. The shared generic def_archive.info has no default tool, and the stock icon payload has no def_rar.info. The ToolsMenu Unarchiver entry also targets Voodoo-X. |
| XAD RAR client | Libs/xad/RAR belongs to xadmaster. Voodoo-X uses xadmaster for archive recognition and extraction. This client is a separate 7,064-byte library plug-in. |
| ZIP disk mount description | Storage/DOSDrivers/ZIP and ZIP.info are for the disk drive. They remain with the shared storage payload. |
| Installer fixture | Local media/Install runs Reference:UnZip against Reference:BCWB.zip before executing the original BCWB script. The helper and installed C/unzip share SHA-256 252a421b4ab790f003cbb9374d052f975e937042a62ae09bf8205d7db557deba. The helper runs from a host-directory mount with executable access. The installed command uses the stock FFS mask. |

[Smoke checks](rebuilt/verification.md)
