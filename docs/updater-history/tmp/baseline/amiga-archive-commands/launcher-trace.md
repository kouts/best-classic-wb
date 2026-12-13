# Batch 30 installed caller trace

The six files enter through the stock installer’s ordinary BCWB_Files copy. The installer has no LhA, LZX or DMS startup hook or protection edit. All six stock files have protection mask 2 and an empty Amiga comment. The installed tree has two bare English guides and no project icons beside them. SDS’s DMS.doc, Update.doc and README.TXT are present in the published self-extractor. The installed DMS distribution consists of the command in C:. [Installer](../../../src/BestClassicWB/BCWB) [Stock paths and checked inputs](archive-comparison.json)

| Shipped caller | Installed path and action |
| --- | --- |
| Directory Opus 4.16 filetypes | Programs/DOpus/s/DirectoryOpus.CFG declares LHA archive, LZX archive and DMS archive. LhA uses LHA -M x {f}, LHA t {f} and LHA v {f}. LZX uses LZX x {f}, LZX t {f} and LZX v {f}. DMS uses DMS write {f} TO {RsEnter device name:DF0:}, DMS test {f} and DMS view {f}. The companion Programs/DOpus/s/DirectoryOpus.CLA also lists DMS, LhA and LHARC, LhA SFX and LZX classes. The Directory Opus manifest owns both files and Programs/DOpus/c/DOpusRT. |
| Directory Opus button bank | Its LHA and LZX buttons call LHA -e -r -x a and LZX -e -r -x a. The checked configuration has prompt-based archive names and selected-file archive variants. Both installed dopus.library copies also contain the upstream built-in LHA add, extract and list definitions, separate from the active BCWB config. |
| Workbench archive defaults | Prefs/Env-Archive/Sys/def_lha.info, def_lharc.info and def_lzx.info point to SYS:Programs/Voodoo-X/Voodoo-x. Voodoo-X uses xadmaster. The installed Libs/xad/LZX is Dirk Stöcker’s 1.9 68020 client already owned by xadmaster. The external client and the command have different sizes, version tags and SHA-256 digests. |
| Workbench DMS default | Prefs/Env-Archive/Sys/def_dms.info points to SYS:Programs/TSgui/TSgui. TSgui has a configurable DMS executable path and offers DMS compression for its disk-image operations. Its executable and options belong to the Batch 21 scope. The shared default icons belong to the stock payload and the whole-install comparison. |
| LZX 1.21r | The registered executable looks up L:lzx.keyfile. Stock spells the installed file L/LZX.Keyfile and its bytes match the public key supplied in two original Aminet archives. |

The runtime checks exercised the configured Directory Opus filetype double-click actions and the Workbench defaults for the three fixture extensions. [Runtime checks](rebuilt/verification.md)
