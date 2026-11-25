# Package update discovery audit

On 25 November 2026, we reviewed the 119 catalogue entries that lacked a discovery rule.
A follow-up against Aminet covered the 54 entries that remained unconfigured. It confirmed
several historical releases and bundled components and added seven sources for manual review.
The audit now provides 25 scripted checks and 47 manual review rules. The 47 unconfigured
entries include seven BCWB-managed selections and 40 entries without an applicable discovery rule.

A scripted result identifies an upstream release. Candidate preparation checks the mapped
members and BCWB metadata. Review the CPU and OS variant in WinUAE. For entries based on several
sources, the discovery rule can monitor the main release while a reviewed manifest carries
the other inputs forward. The archive references in this table also document where historical
or bundled material came from.

| Package | Discovery | Finding |
| --- | --- | --- |
| `3c589` | Scripted | Aminet's current, unversioned archive path has a numeric-only Version header and matching 68k architecture on the paired readme. This check observed `1.5`. [Source](https://ftp.fau.de/aminet/driver/net/3c589.readme) |
| `abackup` | Manual review | Aminet keeps the generic archive path but its paired readme has no Version header. Current release identity cannot be compared automatically. Observed Architecture m68k-amigaos. [Source](https://ftp.fau.de/aminet/disk/bakup/abackup.readme) |
| `acdplay` | No verified source | The standalone 1.6 archive matches the pin by SHA-256. ACDPlay16_Port contains a Portuguese catalog. [Source](https://ftp.fau.de/aminet/disk/cdrom/ACDPlay_16.readme) |
| `amiga-explorer` | Manual review | Cloanto publishes Amiga Explorer as a Windows installer. Extract and compare its embedded 68k build and tool version before treating a setup release as an upgrade. [Source](https://www.amigaforever.com/ae/) |
| `amigakeyremapper` | Manual review | Aminet lists 1.1 for several platforms. Review the m68k AmigaOS 3 executable separately. [Source](https://ftp.fau.de/aminet/util/misc/amigakeyremapper.readme) |
| `arc` | Manual review | The Aminet upload lacks a Version header. Compare the embedded version of the m68k executable. [Source](https://ftp.fau.de/aminet/util/arc/arc.readme) |
| `asyncio` | Scripted | The paired Aminet metadata tracks the combined 68k and WarpOS library. The reported version matches 40.6. [Source](https://ftp.fau.de/aminet/util/libs/asyncioppc.readme) |
| `bcwb-local-help` | BCWB-managed | BCWB assembles this help package from its own material, BestWB guides and the Installer guide. |
| `bcwb-startup` | BCWB-managed | BCWB maintains these startup scripts and the associated icon selections. |
| `bcwb-workbench-icons` | BCWB-managed | BCWB maintains this collection of icon artwork and tooltype overlays. |
| `bcwb-workbench-settings` | BCWB-managed | BCWB maintains this settings selection, which uses ClassicWB OS39 28.2.1 as a historical input. |
| `cardpatch` | Scripted | Aminet's current, unversioned archive path has a numeric-only Version header and matching 68k architecture on the paired readme. This check observed `1.2`. [Source](https://ftp.fau.de/aminet/util/boot/CardPatch.readme) |
| `cardreset` | Manual review | The publisher readme has a 3.0 field after the Aminet metadata header. Compare the PCMCIA tool version manually until the source exposes it in the header. [Source](https://ftp.fau.de/aminet/util/boot/CardReset.readme) |
| `charmap` | Manual review | Aminet readme reports Version 2.0b (not a numeric-only version header), so automated comparison cannot safely determine a newer release. [Source](https://ftp.fau.de/aminet/text/font/CharMap.readme) |
| `clicknot` | No verified source | The standalone m68k release uses a filename specific to 37.3. The audit found the historical upload. [Source](https://ftp.fau.de/aminet/disk/misc/clicknot373.readme) |
| `cnet` | Scripted | Aminet's current, unversioned archive path has a numeric-only Version header and matching 68k architecture on the paired readme. This check observed `1.9`. [Source](https://ftp.fau.de/aminet/driver/net/cnetdevice.readme) |
| `copper-demon` | Manual review | Aminet readme reports Version 3.2 (14.12.96), not a numeric-only version header. Architecture is m68k AmigaOS with AGA/68EC020+ requirements. [Source](https://ftp.fau.de/aminet/util/wb/Copper-Demon.readme) |
| `copyicon` | Manual review | PeterK's live IconLib bundle provides its own version and several variants. Extract the CopyIcon component to verify its separate version and CPU build. [Source](https://ftp.fau.de/aminet/util/libs/IconLib_46.4.readme) |
| `crm` | No verified source | Crunch-Mania 1.91t supplies the library. The bundle and the library have distinct versions. [Source](https://ftp.fau.de/aminet/util/pack/CrMv191t.readme) |
| `datatype-descriptors` | Manual review | This is a mixed selection of six separately released datatype descriptors, with multiple class/matching variants and architecture requirements. Aminet readme evidence for akFAXX is Version 45.65. Manually compare all selected members and author redistribution requirements. [Source](https://ftp.fau.de/aminet/util/dtype/akFAXX-dt.readme) |
| `delitracker` | Manual review | The 2.34 executable patch layers onto the full 2.32 distribution. The two fixed release archives do not expose one interchangeable update asset. [Source](https://ftp.fau.de/aminet/mus/play/DeliTracker234.readme) |
| `device-datatype-icons` | BCWB-managed | BCWB maintains these device and datatype icons and their tooltypes. |
| `directory-opus` | Manual review | The pinned Aminet 4.16 artifact is superseded by official Directory Opus 4 research project prerelease assets (4.17 pre21 listed). Manual review is required to decide stable vs prerelease and verify the matching 68k member/config compatibility. [Source](https://dopus.amigaworld.de/oldhistory.php) |
| `disassembler` | Scripted | Aminet's current, unversioned archive path has a numeric-only Version header and matching 68k architecture on the paired readme. This check observed `40.12`. [Source](https://ftp.fau.de/aminet/util/libs/DisLib.readme) |
| `dms` | No verified source | The DMS 1.11 self-extractor supplies the pinned TURBO GENERIC executable. [Source](https://ftp.fau.de/aminet/disk/misc/dms111.readme) |
| `domime` | No verified source | DefIcons 4.4 supplies DoMIME 1.0 as a bundled member. [Source](https://ftp.fau.de/aminet/util/wb/DefIcons44.readme) |
| `dosdriver-mountlists` | BCWB-managed | BCWB selects mountlists from historical BestWB and BetterWB disks. |
| `dtview2` | Manual review | The author's 68k release is 1.7. The pinned 1.5b baseline needs an alphanumeric comparison and review of the viewer, icon and help. [Source](https://ftp.fau.de/aminet/gfx/show/DTView2.readme) |
| `eagleplayer` | Manual review | The author's Aminet readme lacks a numeric Version header. Compare the classic 68k executable inside the archive. [Source](https://ftp.fau.de/aminet/mus/play/Eagleplayer.readme) |
| `ejectadf` | Scripted | Aminet's current, unversioned archive path has a numeric-only Version header and matching 68k architecture on the paired readme. This check observed `1.0`. [Source](https://ftp.fau.de/aminet/util/wb/EjectADF.readme) |
| `exe2arc` | No verified source | The 68020 and later xadmaster 12.1a archive contains this command. Review it alongside xadmaster. [Source](https://ftp.fau.de/aminet/util/arc/xadmaster020.readme) |
| `fblit` | Manual review | Aminet labels the existing archive 3.79a while BCWB records its embedded 3.79 build. Confirm a binary change before treating a repack as an update. [Source](https://ftp.fau.de/aminet/util/boot/fblit.readme) |
| `filex` | Manual review | The archive advertises 2.7a and offers several CPU executables. Verify the selected builds and preferences editor together. [Source](https://ftp.fau.de/aminet/disk/moni/FileX-68K.readme) |
| `fixiff` | Manual review | ILBMdt 47.7 contains a changed executable with an embedded fixiff 1.1 version. The pin is fixiff 1.0 from ILBMdt 47.6. [Source](https://ftp.fau.de/aminet/util/dtype/ILBMdt.readme) |
| `fmsdisk` | No verified source | The readme identifies FMS 5.01, and the standalone archive matches the pin by SHA-256. [Source](https://ftp.fau.de/aminet/disk/misc/fmsdisk.readme) |
| `fmssys` | Scripted | The primary 68k ADF2FMS upload exposes its own release version. A reviewed candidate must retain the separately sourced fmsdisk guides and BCWB launchers. This check observed `1.3`. [Source](https://ftp.fau.de/aminet/disk/misc/adf2fms.readme) |
| `ftext` | Scripted | The author's base archive has a numeric m68k version. Updates need smoke testing through the FBlit startup route. This check observed `1.7`. [Source](https://ftp.fau.de/aminet/util/boot/FText.readme) |
| `fullpalette` | No verified source | The version-specific archive and numeric header identify the pinned 40.22 release. [Source](https://ftp.fau.de/aminet/util/wb/FullPalette22.readme) |
| `grabiff` | No verified source | The readme identifies 1.00 in prose, and the standalone archive matches the pin by SHA-256. [Source](https://ftp.fau.de/aminet/util/cdity/grabiff.readme) |
| `gtlayout` | No verified source | MagicMenu II supplies the library. The readme describes component versions in prose. [Source](https://ftp.fau.de/aminet/util/wb/MagicMenu_II.readme) |
| `gui4cli` | Scripted | The 68k update archive provides both Gui4Cli and Gui, with a matching numeric version. This check observed `3.8.5`. [Source](https://ftp.fau.de/aminet/dev/gui/gui4cli-update.readme) |
| `guigfx` | Scripted | This specific NoFPU m68k source has a numeric version and matches the variant BCWB installs. This check observed `20.0`. [Source](https://ftp.fau.de/aminet/dev/misc/guigfxlib_nofpu.readme) |
| `gzip` | Scripted | The Amiga Development Environment binary upload has a numeric m68k version. A reviewed candidate must account for its nested tar layout. This check observed `1.2.4`. [Source](https://ftp.fau.de/aminet/dev/gg/gzip-bin.readme) |
| `hackpropack` | No verified source | xfdmaster bundles this helper. The archive header describes xfdmaster's version. [Source](https://ftp.fau.de/aminet/util/pack/xfdmaster.readme) |
| `iconlib` | Manual review | PeterK has a live Aminet publisher package at IconLib_46.4. Its readme reports 46.4.605. This archive contains multiple 68000/68020+ variants and AROS material, so selecting the correct binary for the installed package needs manual review. [Source](https://ftp.fau.de/aminet/util/libs/IconLib_46.4.readme) |
| `ilbm-datatype` | Scripted | Pinned archive is a Wayback snapshot, but publisher Aminet readme is live and now reports 47.7. It describes a single all-in-one binary for any 68k Amiga, so CPU variant selection is unambiguous. This check observed `47.7`. [Source](https://ftp.fau.de/aminet/util/dtype/ILBMdt.readme) |
| `inovamusic` | No verified source | The pinned Directory Opus 5.82 installer supplies InovaMusic. |
| `ixemul` | Manual review | The 80.2 maintainer describes compatibility with the earlier interface. BCWB ships 48.0 for GZIP and UnRAR. [Source](https://ftp.fau.de/aminet/dev/lib/ixemul-80.2-m68k.readme) |
| `janoeditor` | No verified source | The archive matches the pin by SHA-256. Its Version header is 1.01d, which falls outside the numeric parser. [Source](https://ftp.fau.de/aminet/text/edit/JanoEditor.readme) |
| `jfif-datatype` | Manual review | Publisher readme reports 44.19 versus installed 44.16, but describes distinct 68000 and 68020+ decoder variants. Map the correct payload/architecture before automating. [Source](https://ftp.fau.de/aminet/util/dtype/JFIFdt44.readme) |
| `lh` | No verified source | Fred Fish disk 436 supplies LH 1.8. LhA has its own catalogue entry. [Source](https://ftp.fau.de/aminet/misc/fish/fish-0436.readme) |
| `lha` | Manual review | A1K's LHA publisher site exposes current LHA 2.15 as the last original-source release and a separate 2026 rewritten LHA 40.xx line. The rewrite is a plausible but behaviorally distinct alternative. Manual compatibility review required. [Source](https://lha.a1k.org/) |
| `lzx` | No verified source | The archive supplies the registered 1.21r distribution. The installed 68000 build includes the separate Y2K patch. [Source](https://ftp.fau.de/aminet/util/arc/lzx121r1.readme) |
| `magicmenu` | Manual review | The newer branch publishes a 3.1 archive. Review CPU variants and the changed settings and dependencies against BCWB's 2.35 setup. [Source](https://github.com/AmiKit/MagicMenu/releases) |
| `miamidx` | Manual review | Manifest mixes historical pinned archives and/or project/third-party bundle payloads. No single moving feed safely maps to the installed 68k contents. [Source](https://se.aminet.net/comm/tcp/MiamiDx10cmain.lha) |
| `monitor-drivers` | No verified source | The HighGFX'n'more bundle lists the five driver names in the BCWB selection. Its 1.0 version applies to the bundle. [Source](https://ftp.fau.de/aminet/driver/moni/HighGFXnmore.readme) |
| `mpega` | Manual review | The libmad-based 3.1 release includes 68020 builds without an FPU requirement. BCWB ships the older 2.4 integer decoder. [Source](https://ftp.fau.de/aminet/util/libs/mpega_library_3.readme) |
| `mui` | Manual review | Aminet hosts the 3.8 user archive. The MUI developers publish a later AmigaOS 3 user archive separately. [Source](https://github.com/amiga-mui/muidev/releases) |
| `newicon` | No verified source | Aminet's 44.0 is an OS 3.5 replacement. BCWB carries a 45.0 payload compatible with its OS 3.9 source. [Source](https://ftp.fau.de/aminet/util/libs/NewIconEmu.readme) |
| `newmode` | Manual review | The author's NewMode 3.9 upload lacks a numeric Version header. Compare the embedded executable version. [Source](https://ftp.fau.de/aminet/util/cdity/NewMode_V39.readme) |
| `opendrawer` | Scripted | Live publisher release/readme pair has a matching numeric version and applicable m68k payload. Latest versions can be compared automatically. This check observed `0.1`. [Source](https://ftp.fau.de/aminet/util/cli/OpenDrawer.readme) |
| `openurl` | Scripted | The release repository's numeric tag and single named archive identify the release. The installed mappings select its AmigaOS 3 members. This check observed `7.18`. [Source](https://github.com/jens-maus/libopenurl/releases) |
| `parm` | No verified source | The BrowserII WBRun fix includes parm.library 13.6. Its readme describes the command fix. [Source](https://ftp.fau.de/aminet/util/cli/WBRun_fix.readme) |
| `pccard` | Manual review | Aminet package readme reports bundle 1.5 while the installed library is 1.1. Standalone pccard 2.2 is a different build. Manual selection must preserve the intended 1.1 library. [Source](https://se.aminet.net/driver/net/3c589.lha) |
| `pcx-datatype` | No verified source | The standalone readme identifies 39.7 in its release history. [Source](https://ftp.fau.de/aminet/util/dtype/TPD.readme) |
| `pfs3aio` | Scripted | Live publisher release/readme pair has a matching numeric version and applicable m68k payload. Latest versions can be compared automatically. This check observed `3.1`. [Source](https://ftp.fau.de/aminet/disk/misc/pfs3aio.readme) |
| `playsid` | No verified source | DeliTracker 2.32 supplies PlaySID 1.1 through its nested playsid3 archive. The 2.34 announcement describes the player update. [Source](https://ftp.fau.de/aminet/mus/play/DeliTracker232.readme) |
| `pm` | No verified source | The pinned 37.8 archive is preserved by FUNET. The Aminet audit found no matching upload. |
| `popupmenu` | Scripted | Live publisher release/readme pair has a matching numeric version and applicable m68k payload. Latest versions can be compared automatically. This check observed `10.8.6`. [Source](https://ftp.fau.de/aminet/util/libs/pmlib020.readme) |
| `powerpacker` | Manual review | Archive readme has no numeric Version header and the installed payload is specifically the 68020+ library. Verify architecture/build manually. [Source](https://se.aminet.net/util/libs/pplib020.lha) |
| `powersnap` | No verified source | The version-specific archive supplies the 2.2a release. [Source](https://ftp.fau.de/aminet/util/cdity/PowerSnap22a.readme) |
| `ppaint` | Manual review | Application distribution is mixed with separate Aminet icon I/O and historical ClassicWB documentation. Preserve app-local CPU variants and BCWB-selected configuration manually. [Source](https://cdn.cloanto.com/pub/amiga/PPaint.lha) |
| `pploadseg020` | Manual review | Archive contains a specific PPLoadSeg020 executable and 68020+ library. Readme lacks a numeric Version header for the installed 39.1 / 2.1 payload. [Source](https://se.aminet.net/util/libs/pplib020.lha) |
| `printer-drivers` | No verified source | Aminet supplies six standalone Epson and HP sources. BetterWB supplies the other selected drivers. [Source](https://ftp.fau.de/aminet/driver/print/) |
| `printing-icons` | BCWB-managed | BCWB maintains the printing tool icons and tooltypes. |
| `processfile` | No verified source | DefIcons 4.4 supplies the separate 0.23 command. [Source](https://ftp.fau.de/aminet/util/wb/DefIcons44.readme) |
| `processicon` | Manual review | Aminet readme says 1.19 but package executable is 1.21. Exact payload/readme version relationship needs manual review. [Source](https://se.aminet.net/util/wb/ProcessIcon.lha) |
| `rawread` | No verified source | Toni Wilen's standalone rawread readme documents the m68k command. The pin uses the executable date 2001-12-02. [Source](https://ftp.fau.de/aminet/disk/bakup/rawread.readme) |
| `reorg` | No verified source | The author published an Aminet patch from 3.1 to 3.11. The BCWB pin already identifies 3.11. [Source](https://ftp.fau.de/aminet/disk/optim/ReOrg3_11pch.readme) |
| `reqtools` | Manual review | The AROS-based 39.3 port requires a 68020. The pinned user archive's 2.9a repack retained the 38.1436 library. [Source](https://ftp.fau.de/aminet/util/libs/ReqToolsLib.readme) |
| `screennotify` | No verified source | Aminet has the earlier 1.0 release. The pinned 1.2 library comes from AIAB. [Source](https://ftp.fau.de/aminet/util/libs/ScreenNotify10.readme) |
| `scsimounter` | No verified source | The version-specific archive and readme identify 2.03. [Source](https://ftp.fau.de/aminet/disk/misc/SCSIMounter203.readme) |
| `simplefind` | Manual review | The original author published SimpleFind3 1.2 with MUI and NList dependencies. BCWB ships SimpleFind 2.5 from an Aminet CD. [Source](https://ftp.fau.de/aminet/util/dir/simplefind3.readme) |
| `snoopdos` | Scripted | Live publisher release/readme pair has a matching numeric version and applicable m68k payload. Latest versions can be compared automatically. This check observed `3.11`. [Source](https://ftp.fau.de/aminet/util/moni/SnoopDos.readme) |
| `songplayer` | Scripted | Live publisher release/readme pair has a matching numeric version and applicable m68k payload. Latest versions can be compared automatically. This check observed `1.62`. [Source](https://ftp.fau.de/aminet/mus/play/SongPlayer.readme) |
| `superduper` | No verified source | The Aminet readme identifies the archived release as 3.13. Its internal readme still says 3.11. [Source](https://ftp.fau.de/aminet/disk/misc/SD3V13.readme) |
| `tar` | No verified source | The standalone archive matches the pin by SHA-256. The readme supplies the architecture and description. [Source](https://ftp.fau.de/aminet/util/arc/tar.readme) |
| `targa-datatype` | No verified source | The readme identifies Arthur Pijpers's 43.1 release. The archive matches the pin by SHA-256. [Source](https://ftp.fau.de/aminet/util/dtype/targadtype.readme) |
| `tiff-datatype` | Manual review | Package combines TIFF 43.2 class with separate akTIFF descriptors. The latter readme reports unrelated 45.96 metadata and must be reviewed separately. [Source](https://se.aminet.net/util/dtype/TIFFDT.lha) |
| `titleshadow` | Manual review | The AmigaOS upload omits a Version header. The release designation 1.0B and the embedded 1.0 versions differ. [Source](https://ftp.fau.de/aminet/util/boot/titleshadow.readme) |
| `toolalias` | No verified source | The standalone 1.02 executable and guide match the hashes of the files BCWB takes from Fred Fish disk 962. [Source](https://ftp.fau.de/aminet/util/boot/ToolAlias102.readme) |
| `toolsmenu` | Scripted | The author's Aminet metadata tracks the current m68k release and reports 1.11.4. [Source](https://ftp.fau.de/aminet/util/cdity/ToolsMenu.readme) |
| `topaz6` | No verified source | The two font members in ViNCEd 3.110 match the hashes of the pinned ViNCEd 3.107 files. The ViNCEd entry tracks its publisher. [Source](https://ftp.fau.de/aminet/util/shell/ViNCEd.readme) |
| `transadf` | Manual review | The release notes lack a numeric Version header and the archive includes full, RT and Lite variants. BCWB uses the full standard build. [Source](https://ftp.fau.de/aminet/disk/misc/TransADF.readme) |
| `tsgui` | Manual review | The archive and separate readme report different release lines. Check the embedded beta version rather than using the older readme Version field. [Source](https://thomas-rapp.hier-im-netz.de/download.html) |
| `ttengine` | Scripted | The dedicated 68k readme advertises 7.2 and names the same archive it replaced. This check observed `7.2`. [Source](https://ftp.fau.de/aminet/util/libs/ttengine-68k.readme) |
| `unadf` | Manual review | The classic 68k readme still reports 1.2. BCWB carries patched command bytes, so a newer upstream build needs the local fixes reviewed. [Source](https://ftp.fau.de/aminet/disk/misc/UnADF.readme) |
| `unarj` | No verified source | The version-specific upload supplies the 1.04 68030 build. BCWB carries a date-handling patch. [Source](https://ftp.fau.de/aminet/util/arc/UnARJ241_104.readme) |
| `unrar` | Manual review | The newer multiplatform port has a separate maintainer and archive layout. Review the AmigaOS 68k executable and invocation compatibility. [Source](https://github.com/mplpl/unrar_amiga/releases) |
| `untar` | Scripted | Magnus Holmgren's m68k release readme has a numeric Version header. The installed source mapping selects the 68020+ member. This check observed `37.1`. [Source](https://ftp.fau.de/aminet/util/arc/UnTAR_MH.readme) |
| `unzip` | Manual review | The port author's 6.0 release offers 68000 and 68020 builds. Check the required CPU member and the installer and Shell routes before replacement. [Source](https://www.amigaworld.de/blog/software/unzip-6-0/) |
| `viewfonts` | Manual review | The Aminet readme reports 2.02 in its release notes. Compare that text or the embedded executable version during review. The current archive matches the BCWB pin by SHA-256. [Source](https://ftp.fau.de/aminet/text/font/viewfont.readme) |
| `vinced` | Scripted | The Aminet m68k release readme advertises 3.110. A candidate must preserve the separate checked SetVNC source mapping. This check observed `3.110`. [Source](https://ftp.fau.de/aminet/util/shell/ViNCEd.readme) |
| `virusz` | Manual review | The publisher offers beta releases across architectures and media. Compare the classic executable and bootblock database separately. [Source](https://www.vht-dk.dk/amiga/vz/vz.htm) |
| `voodoo-x` | Manual review | The Aminet 1.5 upload lacks a machine-readable release version. A separate Voodoo-X2 source tree needs compatibility and release review. [Source](https://github.com/Hagbard-Celin/xadmaster_Amiga_68k/tree/master/voodoox2) |
| `wbdock` | Manual review | The publisher provides the WBDock2 archive at this URL. A stable version readme was not verified, so compare the embedded executable version. [Source](https://thomas-rapp.hier-im-netz.de/amiga/wbdock2.lha) |
| `wbrun` | No verified source | The authors' BrowserII 3.03 fix matches the pin by SHA-256. The separate WBRun upload includes older 1.3 and 2.0 builds. [Source](https://ftp.fau.de/aminet/util/cli/WBRun_fix.readme) |
| `wbstart` | No verified source | The 45.1a compatibility package matches the pin by SHA-256. WBStart 2.2 is the earlier implementation by a different author. [Source](https://ftp.fau.de/aminet/util/libs/WBStartEmu.readme) |
| `whdload` | Scripted | The publisher lists a versioned user LZX. Listing 20.1 confirmed the WHDLoad, DIC, RawDIC, and Patcher members. [Source](https://whdload.de/whdload/) |
| `whdloadcd32` | Scripted | The publisher's versioned 20.1 user LZX contains the separate WHDLoadCD32 command. [Source](https://whdload.de/whdload/) |
| `xadmaster` | Manual review | The 68k 13.0 beta uses a separate client set. The locally tested TestBuild 3 still reproduced the Unix ARJ timestamp defect. [Source](https://github.com/Hagbard-Celin/xadmaster_Amiga_68k/releases) |
| `xcourier` | No verified source | MagicWB 2.1p supplies the bitmaps. BCWB carries the stock descriptor through ClassicWB. [Source](https://ftp.fau.de/aminet/util/wb/MagicWB21p.readme) |
| `xen` | No verified source | MagicWB 2.1p supplies the bitmaps. BCWB carries the stock descriptor through ClassicWB. [Source](https://ftp.fau.de/aminet/util/wb/MagicWB21p.readme) |
| `xfdmaster` | Manual review | The upload reports a composite 1.38 / 39.15 field for the bundle and its library. Review both the library and external depackers. [Source](https://ftp.fau.de/aminet/util/pack/xfdmaster.readme) |
| `xhelvetica` | No verified source | MagicWB 1.2p and 2.1p supply the selected sizes. The separate EuroXHelv upload is a third-party modification. [Source](https://ftp.fau.de/aminet/util/wb/MagicWB21p.readme) |
| `xpkmaster` | Manual review | The upload uses a 5.2a release label. BCWB's plug-in set is assembled from several sources and needs individual variant review. [Source](https://ftp.fau.de/aminet/util/pack/xpk_User.readme) |
| `xvs` | Scripted | The classic m68k readme advertises 33.49. The archive contains the expected xvs.library member. [Source](https://ftp.fau.de/aminet/util/virus/xvslibrary.readme) |
| `zip` | Manual review | The 68k 2.32 community rebuild enables all options. The pinned 2.2 Amiga build was selected for low memory use and omits encryption. [Source](https://ftp.fau.de/aminet/util/arc/ZIP232.readme) |
| `zoo` | No verified source | The historical archive preserves the pinned 2.10 Amiga port by Olaf Seibert. [Source](https://ftp.fau.de/aminet/util/arc/zoo2-10.readme) |
