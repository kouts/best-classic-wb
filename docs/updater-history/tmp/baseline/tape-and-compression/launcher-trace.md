# Batch 32 installed caller and ownership trace

The stock installer copies the three commands and the English gzip guide in its general BCWB_Files copy. The explicit execute-bit changes at the end of the installer do not include these commands. The four package-owned files have protection mask 2 and empty Amiga comments. C, Locale, Locale/Help and Locale/Help/english are shared drawers with mask 0 and empty comments. No executable or guide icon belongs to these three packages. [Installed metadata](archive-comparison.json) [Installer](../../../src/BestClassicWB/BCWB)

| Shipped route | Literal target and ownership |
| --- | --- |
| Directory Opus TAR | The existing Directory Opus configuration matches *.tar. Its extract and double-click command is TAR -x -f {f}. Its test and list command is TAR -t -f {f}. The observed double-click routes through Programs/DOpus/c/DOpusRT. |
| Directory Opus GZIP | DirectoryOpus.CLA recognizes the GZIP header and DirectoryOpus.CFG includes *.gz. The extract and double-click command is GZIP -d {f}. Tests use GZIP -t {f} and list uses GZIP -l -v {f}. The observed double-click routes through DOpusRT. |
| Standalone UnTAR | The 68020+ AmigaDOS extractor is installed as C:UnTAR. The publisher's syntax is UnTAR FILE [TO drawer] [LIST]. The shipped startup and Directory Opus config do not reference UnTAR. Its built-in inflate handles a compressed TAR without the standalone gzip command. |
| Workbench archive defaults | ENVARC:Sys/def_gzip.info is a shared project icon with SYS:Programs/Voodoo-X/Voodoo-X as the default tool. There is no dedicated stock def_tar.info or def_tgz.info. The generic def_archive.info has no default tool. ToolsMenu's Unarchiver also targets Voodoo-X. |
| TSgui | Programs/TSgui/TSgui.guide and the executable describe optional GZIP image operations. Its stock program default searches the DOS path for GZIP, with a configurable executable path and a pipe. TSgui retains its own package. |
| Other format consumers | The standalone C:xadUnTar and XAD Tar/GZip clients are owned by xadmaster. The Libs/xfd/GZip external depacker is owned by xfdmaster. TransADF has its own GZip options and embedded inflate/deflate support. UnADF uses xfdmaster. These retain their existing ownership. |
| gzip documentation | SYS:Locale/Help/english/gzip.guide is a plain installed file opened explicitly with MultiView. |
