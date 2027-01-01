# Local BCWB package builds

The catalogue includes Directory Opus 4.17pre21, FBlit 3.79, SnoopDos 3.11, GameRunWB 1.1.2, DeliTracker 2.34, EaglePlayer 2.06, INOVAMusic 3.1, mpega.library 3.2, playsid.library 1.10, ACDPlay 1.6, DTView2 1.7, MUI 3.8, guigfx.library 20.0, render.library 32.0, WHDLoad 20.1, WHDLoadCD32 20.1, WBDock 2.907, PeterK IconLib 46.4.605, NewIconEmu 45.0, FText 1.7, FullPalette 40.22, TitleShadow 1.0B, ViNCEd 3.110, OpenDrawer 0.1, WBRun 2.2, OpenURL 7.18, MagicMenu 3.2, ToolsMenu 1.11.4, PopupMenu.library 10.8.6, ClickNot 37.3, ToolAlias 1.02, WBStartEmu 45.1a, CharMap 2.0b, NewMode 3.9, PowerSnap 2.2a, Personal Paint 7.1c, GrabIFF 1.00, ILBM 47.6, JFIF 44.19, PCX 43.7, Targa 43.1, TIFF 43.2, fixiff 1.1, topaz6, XCourier, XEN, XHelvetica, ttengine.library 7.2, FileX 2.7a, JanoEditor 1.01d, SimpleFind 2.5, ABackup 5.22, SuperDuper 3.13, ReOrg 3.11, and BenchTrash 1.80 based on BestClassicWB 2.1.12. Each entry maps an archive member or a BCWB source file to a path on `SYS:`, with the expected SHA-256, Amiga protection mask, and comment.

For this release, keep ixemul on the 48.x line. The ixemul 80.x checks remain informational.

Directory Opus 4.17pre21 uses the matching pre21 program, library and tools. Its executable reports pre20; the existing BCWB configuration was saved in the newer format with centered listers, while replacement icons remain in the tracked BCWB payload. The Aminet archives supply the application, library, and class-file add-on. Accented paths follow the [installed name rule](#accented-names). FBlit takes `FBlit.cfg` from the BCWB payload and records the executable protection setting on `C/FBlit` separately from the other files. The BCWB system supplies the shared startup scripts. The WBDock manifest maps the dock settings.

EaglePlayer 2.06 opens MP2 and MP3 from Workbench using the existing BCWB icon artwork. MP2 uses `C:EaglePlayerOpen` to pass the selected path to EaglePlayer as a `loadmodule` argument. The installer preserves the stock MP2 signature and adds `.mp2` recognition to DefIcons. EaglePlayer defaults to its 8-bit amplifier. The `mpega` entry owns the 3.2 Hi-Fi library, the publisher's recommended no-FPU build. EaglePlayer also bundles the earlier 2.4 integer library; the shared installed library is owned by `mpega`. The stock payload and installed inventory contain no `C/mpega` command. INOVAMusic 3.1 remains a checked BCWB release input while its exact upstream archive is unresolved. The MUI and asyncio packages own their shared files.

Rebuild `C:EaglePlayerOpen` from `tools/amiga/eagleplayer_open.c` with the pinned Amiga GCC image. Run from the repository root on Linux.

```sh
docker run --rm --network none --user "$(id -u):$(id -g)" \
  -v "$(pwd):/work" -w /work \
  amigadev/crosstools@sha256:9c81fcd973058fb37f1ca5b1c608c65473dc1dd657ab5c8533e7b43b80f01cf3 \
  m68k-amigaos-gcc -m68000 -noixemul -std=c99 -Os -Wall -Wextra -Werror -s \
  -o src/BestClassicWB/BCWB_Files/C/EaglePlayerOpen tools/amiga/eagleplayer_open.c
```

The independent `playsid` entry pins playsid.library 1.10 to the publisher repository commit. DeliTracker activates its DeliSID player and the installer enables execution. DeliTracker retains its PlaySID documentation and icon. No PlaySID application or `L` handler is installed. ACDPlay uses the pinned 1.6 executable and the BCWB replacement icon, including its `scsi.device` unit 1 settings. Stefano Giovannozzi's Aminet 1.7 release supplies the DTView2 executable and English help file. The checked BCWB icon preserves the shipped artwork and DEFAULTDIR=sys: tooltype. [DTView2 release](https://ftp.fau.de/aminet/gfx/show/DTView2.lha) Shared help and system drawers are not owned by these packages.

MUI maps the installed `Expansion/MUI` tree, including its shared custom classes, and the BCWB default MUI icon in `ENVARC:Sys`. The MUI 3.8 archive supplies the stock 19.35 master library. Matching class archives supply Guigfx.mcc 19.2, HTMLtext and SpeedBar files. The checked BCWB payload supplies replacement icons, extra graphics, and classes with no verified matching archive. The system startup script supplies the MUI assignments. Per-application MUI preferences and shared system drawers remain outside these packages.

The `guigfx` entry pins the NoFPU 20.0 library and its readme. The 68020 library also matches EaglePlayer's bundled copy. The `render` entry keeps the stock 68020 version 31.0 from the checked BCWB payload while the exact archive is unresolved.

WHDLoad 20.1 build 7190 and WHDLoadCD32 20.1 build 7191 match the publisher's pinned user archive. BCWB supplies the selection glow for the History.txt, WHDLoad.html and rawkey.html document icons. The `whdload` manifest owns the complete `Expansion/WHDLoad` drawer, the standard loader and DIC, RawDIC and Patcher in `C:`, and the `S:` inputs. The `whdloadcd32` manifest owns the CD32 command in `C:`. The checked BCWB payload supplies the four drawer icons, three files in `S:` and `Devs/Kickstarts.info`. The installer creates the matching empty `Devs/Kickstarts` drawer for user-supplied ROMs. The reference templates under `Expansion/WHDLoad/S` match upstream.

GameRunWB 1.1.2 replaces iGame at `SYS:Programs/GameRunWB`. The shipped archive supplies both CPU builds, the AmigaGuide, and translations. Both launchers retain their saved positions and glow when selected. BCWB retains the original drawer and guide artwork in refreshed Workbench icon snapshots and ships the reviewed `whd-launcher.prefs` defaults. WBDock opens GameRunWB from the former iGame slot. In GameRunWB, choose **Library > Game Locations...** to add and scan existing game drawers. [GameRunWB release](https://github.com/kouts/game-run-wb/releases/tag/v1.1.2)

WBDock 2.907 maps 65 files and 19 drawers in `Expansion/WBDock2` and `WBStartup`. Both executables match the pinned publisher archive. The BCWB payload supplies the active dock list, its pattern, and the differing icons. The startup icon points to the stock dock list, whose second item targets `SYS:Programs/DOpus/DirectoryOpus`, which loads its BCWB `s/DirectoryOpus.CFG`. The French and Turkish archive member names use Latin-1. The builder accounts for 7-Zip's Windows OEM filename conversion.

In the 2.1.12 release the Directory Opus executable had protection mask 2, which blocked its WBDock launch. The executable now takes its runnable flag from the upstream archive, and the WBDock item opens Directory Opus with its BCWB configuration. The full 2.1.12 rebuild still reproduces the old mask.

NewMeter and TinyMeter own 207 files and 14 drawers, including the dormant TinyMeter Enable tree and the active NewMeter pair in WBStartup. The archived NewMeter 1.439 release supplies five exact catalogs and five exact translation sources. The pinned publisher release supplies both NewMeter 1.466 executables. Checked BCWB inputs preserve the release icons, Tooltypes and the optional TinyMeter profile. Tinic Urou's TinyMeter V4.31 Aminet release supplies the exact executable, all three patterns and all 184 pictograms. Workbench starts the NewMeter copy with a 4096-byte stack, IDLETASK enabled and an empty WIFIDEVICE. The shared Expansion and WBStartup drawers stay with the existing payload. [Archived NewMeter publisher download](https://web.archive.org/web/20240828114846id_/https://thomas-rapp.hier-im-netz.de/downloads/newmeter.lha) [Aminet TinyMeter release](https://ftp.fau.de/aminet/util/wb/Tinymeter_V431.lha)

The `iconlib` entry maps the shipped `Libs/icon.library` and `Locale/Help/english/IconLib.guide`. Peter Keunecke's release is 46.4.582. Its AmigaOS 3.2-compatible TrueColor variant identifies as `icon.library 51.4.582 (TC020)`. Both stock files match the archived release listing by size and LhA CRC-16. The original build-582 download remains unresolved, so the catalogue pins the BCWB files by SHA-256. The distribution installer backs up the target OS library as `Libs/icon.library.bak` before copying the payload. [Archived Aminet listing](https://web.archive.org/web/20240323222904/http://aminet.net/package/util/libs/IconLib_46.4)

The `newicon` entry owns `Libs/newicon.library`, Stephan Rupprecht's NewIconEmu 45.0. The checked BCWB file matches the NewIconEmu on local AmigaOS 3.9 media by SHA-256. NewIconEmu exposes the NewIcons API using `icon.library`. The BCWB install adds no NewIcons startup hook or handler in `L:`. System default icons, application icons, and the shared startup scripts retain their existing ownership.

FText 1.7 matches Aminet for both the command and its readme. It requires FBlit 3 or later, Fast RAM, and a 68020 or later. The shared BCWB startup sequence runs FText just after FBlit, and the stock installer enables execute permission on both commands. [FText archive](https://aminet.net/util/boot/FText.lha)

The FullPalette editor and FPPrefs helper each identify as 40.22 and match the Aminet archive. The installer enables execution on `C/FPPrefs` and startup runs it after IPrefs. The preset edit and activation marker match BetterWB. The checked BCWB payload supplies the active palette, its icon, both editor icons, and the adapted activation script. The installed system already loads FPPrefs through its startup sequence, while the legacy activation preset expects BetterWB paths. [FullPalette archive](https://aminet.net/util/wb/FullPalette22.lha) [BetterWB disk 5 archive](https://raw.githubusercontent.com/henrikstengaard/betterwb-package/9a2d320d9cc4bb19c5895dc71988148010e1de0f/package/BetterWB5.zip)

The TitleShadow 1.0B archive supplies the 1.0 command, preferences editor and English guide. The checked BCWB payload supplies the preferences icon and Workbench settings. The shared startup sequence requests TitleShadow before IPrefs. Stock and rebuilt startup both leave the patch inactive because `C/TitleShadow` lacks execute permission. Enabling execution on a disposable rebuilt copy started the patch and rendered the configured title shadow. The preferences editor opens through Workbench with its stock protection. [TitleShadow archive](https://aminet.net/util/boot/titleshadow.lha)

ViNCEd 3.110 and its SetVNC 41.50 preferences editor share one catalogue entry. The 3.110 release supplies the library, English guide and three mount files. The 3.95.1 archive supplies the encoded SetVNC 41.50 overlay executable. The builder applies the same decoding as the publisher and verifies the installed executable by SHA-256. The checked BCWB payload supplies the installed preferences, guide path and icons. Workbench opens the ViNCEd console through `System/Shell_VNC.info`. The `Prefs/SetVNC.info` project points to the preferences editor in `C:`. The shared startup sequence mounts the DOSDrivers and exposes the preferences through `ENV:`. The standard Shell continues to use `CON:`. Both stock and rebuilt AmigaOS 3.2.2.1 reproduced the SetVNC launch failure with stock protection. Enabling execution on a disposable copy opened the Workbench preferences editor and the English guide. [ViNCEd 3.110 archive](https://ftp.fau.de/aminet/util/shell/ViNCEd.lha) [ViNCEd 3.95.1 archive](https://web.archive.org/web/20200916174900id_/https://aminet.net/util/shell/ViNCEd.lha)

OpenDrawer 0.1 and WBRun 2.2 match the pinned Aminet executables. Directory Opus calls OpenDrawer on its source drawer. WBRun launches Workbench programs from a Shell and ships with its English documentation. The same archive also matches the installed `parm.library` 13.6, which is tracked separately as a shared dependency. For Workbench launches, iGame uses WBRun when the AmigaOS `WBLoad` command is absent. [OpenDrawer archive](https://aminet.net/util/cli/OpenDrawer.lha) [WBRun archive](https://aminet.net/util/cli/WBRun_fix.lha)

OpenURL 7.18 supplies the OS3/m68k command, library and English guide. The checked BCWB payload supplies the preferences icon and saved `ENVARC:OpenURL.prefs`. The stock startup exposes it through `ENV:`. The installed Processfile script and SimpleFind guide invoke the command. WHDLoad and Voodoo-X use the shared library. [OpenURL archive](https://aminet.net/comm/www/OpenURL-7.18.lha)

Stock and rebuilt AmigaOS 3.2.2.1 both reject the three Shell launchers with `file is not executable`. On a disposable copy with execution enabled, OpenDrawer opened a RAM drawer and WBRun passed a local guide to MultiView. OpenURL dispatched a local HTML file to an ARexx receiver after enabling the IBrowse entry in the RAM-only profile.

MagicMenu 3.2 uses the publisher’s 68k commodity. The original 2.30 guide remains for historical context; the current readme and license accompany the update. The checked BCWB payload supplies the icons and existing saved preferences, including the enabled menu patch and the Right Amiga+Space shortcut. [MagicMenu 3.2 release](https://github.com/AmiKit/MagicMenu/releases/tag/v3.2)

The ReAction editor packages each install one executable. OpenURL Prefs owns `Prefs/OpenURL`, FBlit Prefs owns `C/FBlitGUI`, and MagicMenu Prefs owns `Prefs/MagicMenuPrefs`. Their GitHub release tags track editor updates independently of the runtime packages, which still supply the command, library or commodity as applicable, and any existing icons and default profiles. Updating an editor package on a running BCWB installation preserves the saved preferences. [OpenURL Prefs](https://github.com/kouts/openurl-prefs) [FBlit Prefs](https://github.com/kouts/fblit-prefs) [MagicMenu Prefs](https://github.com/kouts/magicmenu-prefs)

ToolsMenu 1.11.4 matches the archived Aminet command and readme. The BCWB startup icon stores five Tools menu entries, including File Manager and Help. The stock installer separately moves the AmigaOS MenuTools commodity to `SYS:Tools/Commodities` and overlays its BCWB icon. [Archived ToolsMenu 1.11.4 release](https://web.archive.org/web/20210211040614id_/http://aminet.net/util/cdity/ToolsMenu.lha)

The standalone PopupMenu.library 10.8.6 archive supplies the 68020 library and its readme. EaglePlayer bundles the same library bytes. SimpleFind, Directory Opus, BWin.mcc and the EagleAMPGui engines reference the shared library. MagicMenu uses its own Intuition menu patch. [PopupMenu 68020 archive](https://aminet.net/util/libs/pmlib020.lha)

ClickNot 37.3 matches the Aminet executable and English documentation. The checked BCWB icon controls its placement in `WBStartup`. ClickNot runs at Workbench startup, sets the no-click flag for each available floppy drive, and exits. [ClickNot archive](https://aminet.net/disk/misc/clicknot373.lha)

ToolAlias 1.02 matches Fred Fish disk 962 for its executable and English documentation. The checked BCWB icon in `Tools/Commodities` retains `CX_POPUP=FALSE`, so launch starts the commodity without opening its settings. ToolAlias defaults to Control+Alt+T, the same shortcut advertised by ToolsMenu. Stock BCWB installs ToolAlias for manual launch and ships no `S:ToolAlias.config`. [Fred Fish disk 962](https://aminet.net/misc/fish/fish-0962.lha)

WBStartEmu 45.1a matches the installed `Libs/wbstart.library`, `L/wbstart-handler` and English documentation. The embedded library ID reads 45.1, the live API reports 2.2, and the compatibility handler identifies as 2.0. The library forwards legacy Workbench launches through `workbench.library`. The handler accepts requests from older clients and forwards them to the library. WBDock, SimpleFind, DoMIME and TinyMeter contain references to the shared library. [WBStartEmu archive](https://aminet.net/util/libs/WBStartEmu.lha)

CharMap 2.0b, NewMode 3.9, and PowerSnap 2.2a match the pinned Aminet executables and English help. The PowerSnap archive also supplies the installed handler in `L:`. The checked BCWB tool icons preserve their artwork, positions, and tooltypes. CharMap opens from `Tools`, and NewMode and PowerSnap are installed for manual launch in `Tools/Commodities`. [CharMap archive](https://aminet.net/text/font/CharMap.lha) [NewMode archive](https://aminet.net/util/cdity/NewMode_V39.lha) [PowerSnap archive](https://aminet.net/util/cdity/PowerSnap22a.lha)

Personal Paint 7.1c owns the complete `Programs/PPaint` tree and its drawer icon. Cloanto supplies the application, four copies of PPView 1.2, the CPU and Agnus blitters, most I/O modules, fonts, documents, scripts and sample artwork. The separate Aminet Icon I/O archive supplies the module with the 5.17 version string. The preserved ClassicWB v28 OS39 bundle supplies the stock README, FAQ and six historical AmigaGuide or registration files. The checked BCWB payload supplies all 95 reviewed icons and the customized `Startup_1.set`. The saved startup settings select the Agnus and 68000 blitters. Shared icon libraries, picture datatypes and ARexx keep their existing ownership. [Cloanto download](https://www.amigaforever.com/classic/download/) [Personal Icon I/O archive](https://aminet.net/gfx/ppaint/pio_icon.lha) [ClassicWB OS39 bundle](https://github.com/henrikstengaard/classicwb-os39-package/releases/tag/28.2.1)

GrabIFF 1.00 uses the Aminet executable, `L/GrabIFFHandler` and English `GrabIFF.Doc`. The checked BCWB icon preserves its artwork and position. The commodity starts from `Tools/Commodities` and uses Control+Left Amiga by default. Hold that qualifier and press S to capture the current screen to RAM. [GrabIFF archive](https://aminet.net/util/cdity/grabiff.lha)

ILBM 47.6 uses Richter’s all-in-one 68k class, descriptor, and English readme from the archived Aminet release. Tron’s PCX 43.7 class uses the separate PCX-DT43 archive; the descriptor and older English guide remain from TPD. The JFIF 44.19 68020+ class uses the pinned Aminet archive; its older English guide remains a checked BCWB input. The JFIF descriptor matches the archived 44.18 and 44.15 releases. All three descriptor icons come from the checked BCWB payload. The shared startup sequence refreshes the datatype registry. Before the payload copy, the distribution installer moves the original AmigaOS ILBM and JPEG classes to Storage and removes the original JPEG descriptor and icon. [ILBM 47.6 archive](https://web.archive.org/web/20240509074210id_/http://de6.aminet.net/util/dtype/ILBMdt.lha) [JFIF 44.18 archive](https://web.archive.org/web/20240507140030id_/http://de.aminet.net/aminet/util/dtype/JFIFdt44.lha) [PCX 43.7 archive](https://aminet.net/util/dtype/PCX-DT43.lha) [TPD descriptor archive](https://aminet.net/util/dtype/TPD.lha)

Arthur Pijpers's Targa 43.1 archive supplies the 68000 class, filename-matching descriptor and English guide. Bert Wynants's TIFF 43.2 archive supplies the class, the descriptor for both TIFF byte orders and the English guide. The akTIFF archive supplies the two additional byte-order descriptors that name the akTIFF class. The checked BCWB payload supplies the four descriptor icons. The Workbench TIFF default icon belongs to the shared BCWB defaults. The stock installer copies these additions and startup registers the descriptors through AddDataTypes. [Targa 43.1 archive](https://aminet.net/util/dtype/targadtype.lha) [TIFF 43.2 archive](https://se.aminet.net/util/dtype/TIFFDT.lha) [akTIFF archive](https://se.aminet.net/util/dtype/akTIFF-dt.lha)

The fixiff 1.1 command comes from the ILBM 47.7 archive; the ILBM datatype remains at 47.6 pending compatibility review. The ILBM entry owns its English readme, which documents the command. The command is installed with Shell execution enabled.

The pinned ViNCEd 3.107 archive supplies the topaz6 descriptor and its 8-pixel extended bitmap. The installed ViNCEd guide describes it as an optional console font. [ViNCEd 3.107 archive](https://web.archive.org/web/20240509064829id_/http://sg.aminet.net/util/shell/ViNCEd.lha)

MagicWB 2.1p supplies the exact XCourier bitmaps at 11, 13, and 15 pixels and XEN bitmaps at 8, 9, and 11 pixels. Bloodwych's ClassicWB OS39 v28 and its HstWB conversion supply the descriptors in their installed record order. The shipped Font preferences select XEN at 11 pixels as System Default Text. Directory Opus, DeliTracker, and MUI also reference XEN. MUI owns its XEN images and preset. [MagicWB 2.1p archive](https://se.aminet.net/util/wb/MagicWB21p.lha) [ClassicWB OS39 v28](https://classicwb.abime.net/classicweb/downloados39.htm) [HstWB conversion](https://github.com/henrikstengaard/classicwb-os39-package/releases/tag/28.2.1)

MagicWB 2.1p supplies the exact XHelvetica bitmaps at 9 and 13 pixels. Checked BCWB inputs preserve the 11-pixel bitmap and the descriptor's 9, 13, 11 record order. Directory Opus, EaglePlayer, MUI and the optional TinyMeter profile reference the family. [MagicWB 2.1p archive](https://se.aminet.net/util/wb/MagicWB21p.lha)

Grzegorz Kraszewski's TTEngine 7.2 m68k archive supplies the AmigaOS 3.0 68020 library and its English readme. TTEngine opens TrueType files directly. Its package owns `Libs/ttengine.library` and `Locale/Help/english/ttengine.readme`. The two bundled LCARS TrueType files belong to the WBDock entry. [TTEngine 7.2 m68k archive](https://se.aminet.net/util/libs/ttengine-68k.lha)

FileX 2.7a uses the four 68k builds from Aminet. The default executable matches the 68020 build. The archive also supplies its manuals, English guides, ARexx examples and language catalogs. The checked BCWB inputs preserve all twelve icons. ReqTools is an optional shared dependency tracked separately. [FileX 2.7a archive](https://se.aminet.net/disk/moni/FileX-68K.lha)

JanoEditor 1.01d uses the Aminet 68020 editor, JanoPrefs, guides, catalogs and source tree. The checked BCWB inputs preserve eleven icons and the saved preferences at `ENVARC:JanoEditor.prefs`. [JanoEditor 1.01d archive](https://se.aminet.net/text/edit/JanoEditor.lha)

The original SimpleFind 2.5 distribution on Aminet CD 30 supplies the 14 January 1999 preferences editor and English guide. The author’s 22 January 1999 bug-fix archive supplies the updated application. Checked BCWB inputs preserve the four icons and the saved profile beside the preferences editor in `SYS:Prefs`. SimpleFind defaults to a profile in its own drawer, and its installed icon leaves the profile override unset. PopupMenu, WBStartEmu and OpenURL keep their existing catalogue entries. [Aminet CD 30 archive](https://discmaster.textfiles.com/file/3300/Aminet%2030%20%281999%29%28Schatztruhe%29%5B%21%5D%5BApr%201999%5D.iso/Aminet/util/dir/simplefind.lha)

ABackup 5.22 uses the pinned archive for the application, ABackupPrefs 38.4 and both English guides. BCWB installs the editor as `SYS:Prefs/ABackup` and puts both guides beside the application. Checked BCWB inputs preserve five icons and `ENVARC:ABackup.prefs`. The shared startup sequence exposes the saved settings through `ENV:`. [ABackup archive](https://se.aminet.net/disk/bakup/abackup.lha)

SuperDuper 3.13 uses the pinned archive for the main executable, all three helpers and six documents. The `SD` member identifies as 37.13 and installs as `SuperDuper`. The helpers stay in its Programs drawer. The checked BCWB inputs preserve four icons. [SuperDuper archive](https://se.aminet.net/disk/misc/SD3V13.lha)

ReOrg 3.11 uses the preserved 3.1 release for the English documents, preferences, and two companion files. The publisher’s 3.11 patch applied to the original executable reproduces the stock binary by SHA-256. The manifest uses the checked BCWB executable for host-only builds and retains four checked BCWB icons. The English guide is beside the application. The stock installer copies all three packages with its standard payload operation. [ReOrg 3.1 archive](https://ftp.funet.fi/pub/amiga/utilities/disk/ReOrg-3.1.lha) [ReOrg 3.11 publisher patch](https://ftp.funet.fi/pub/amiga/utilities/disk/ReOrg-3.11-patch.lha)

TSgui 2.6 beta 25 owns the Programs drawer and its adjacent icon. The publisher's 2.6b25 archive supplies the exact bilingual 2.5 guide. The checked BCWB payload supplies the unresolved beta 22 executable and all three stock icons. Stock ships no S:tsgui.prefs or TSgui catalogs. Standard floppy transfers use trackdisk.device. Optional compression uses the shared GZIP and DMS commands. Directory Opus and the Workbench DMS default icon point to the installed executable. The ADF default icon points to DAControl. [Thomas Rapp's TSgui download](https://thomas-rapp.hier-im-netz.de/download.html)

TransADF 4.0.46 and UnADF 1.2 match the pinned Aminet command and documentation members. TransADF is the full build with statically linked zlib. UnADF uses xfdmaster.library for optional compressed input. Both Shell commands live in C: with documentation under Locale/Help/english. Directory Opus calls TransADF for image writes and UnADF for listing and extraction. The Directory Opus config, Workbench default icons, and shared dependencies retain their existing ownership. [TransADF archive](https://se.aminet.net/disk/misc/TransADF.lha) [UnADF archive](https://se.aminet.net/disk/misc/UnADF.lha)

The `rawread` entry pins Toni Wilen's 2 December 2001 m68k build, which matches the sole installed path, `C/rawread`, by SHA-256. The Aminet readme is a separate download. The shipped Directory Opus configuration calls the command for its ADF and Raw Read actions. TSgui includes its own Rawread-derived code. [rawread archive](https://se.aminet.net/disk/bakup/rawread.lha) [Aminet readme](https://se.aminet.net/disk/bakup/rawread.readme)

FMSsys maps `Programs/FMSsys` and its drawer icon. Aminet supplies Legionary's ADF2FMS 1.3 and both FMS guides. Checked BCWB inputs supply the Workbench icons, Bloodwych's `MountFMS` launcher, and the `Unit0` virtual floppy. ADF2FMS opens `fmsdisk.device` directly and uses the shared `reqtools.library` for its requesters. The Directory Opus configuration retains its shipped reference to `SYS:Programs/FMSys/MountFMS`. [ADF2FMS archive](https://se.aminet.net/disk/misc/adf2fms.lha)

The `fmsdisk` entry owns `Devs/fmsdisk.device` 5.01 and the complete `Devs/Mountlist`. Both match the pinned FMS archive, including the four double-density definitions for `FF0:` through `FF3:`. The FMSsys launcher assigns `FMS:` and uses `Mount` and `Format` to set up `FF0:`. [FMS archive](https://se.aminet.net/disk/misc/fmsdisk.lha)

PFS3AIO 3.1 supplies both 68000-compatible handlers in `Expansion/PFS3AIO`. Each reports filesystem version 19.2 dated 2 October 2018. The custom build supports RDB loaders that cannot handle hunk relocations. The checked BCWB payload supplies the drawer icon. Both handlers are shipped for manual filesystem setup. [PFS3AIO archive](https://se.aminet.net/disk/misc/pfs3aio.lha)

SCSIMounter 2.03 uses the Aminet 68k tool and English guide. The checked BCWB icon retains its artwork, position and tooltypes, including `DEVICE=scsi.device`, `CX_POPUP=Yes` and `CX_POPKEY=alt shift f10`. The Workbench tool is available for manual launch. [SCSIMounter 2.03 archive](https://se.aminet.net/disk/misc/SCSIMounter203.lha)

The `pccard` manifest supplies the classic 68k `pccard.library` 2.2, byte-identical to the Prism2 2.9 bundle. Both Prism2 and 3C589 use it to parse PC Card CIS data. CNet uses `card.resource` directly. [pccard 2.2 source and binary](https://se.aminet.net/util/libs/pccard.lha)

CardPatch 1.2 uses the Aminet command and the readme inside the archive. Stock puts the readme under `Locale/Help/english` and leaves the CardPatch and CardReset lines disabled in the shared startup sequence. [CardPatch 1.2 archive](https://se.aminet.net/util/boot/CardPatch.lha)

CardReset 3.0 uses the pinned Aminet m68k command and in-archive readme. It uses card.resource ownership and the Gayle PCMCIA registers on the A600 or A1200. The shared startup sequence leaves its TICKS 50 invocation commented out. [CardReset archive](https://se.aminet.net/util/boot/CardReset.lha)

EjectADF 1.0 uses the pinned Aminet Workbench startup script, ejection script and in-archive readme. The checked BCWB project icon retains the stock artwork, position and ARexx tooltypes. Workbench adds Eject ADF image to the Tools menu. The handler uses AmigaOS 3.2 DAControl and trackfile.device for selected guest-mounted ADF images. Workbench reserves Right Amiga+period for Clean Up by Column, which takes precedence over the requested shortcut on 3.2.2.1. [EjectADF archive](https://se.aminet.net/util/wb/EjectADF.lha) [Workbench shortcuts](https://wiki.amigaos.net/wiki/Using_the_keyboard_to_control_Workbench)

AmiNetXDuo 1.0.0 Minimal provides the IPv4 TCP/IP stack, the original 68k `anxnet.device` and selected setup and diagnostic tools. BCWB keeps networking off at boot and ships an empty `DEVS:NetInterfaces` drawer. The `Internet/AmiNetXDuo` drawer uses BCWB's network drawer artwork and provides the full guide, NetSwitch, NetMeter and optional DHCP templates for A2065, CNet, 3C589 and Prism2. NetPrefs opens from Workbench Prefs. The existing `cnet.device` and `3c589.device` packages retain their ownership. [AmiNetXDuo release](https://github.com/tinic/AmiNetXDuo/releases/tag/v1.0.0)

Prism2 2.9 supplies the 68k SANA-II driver, WirelessManager, wpa_passphrase, the bundled Hermes I and Hermes II firmware, and the original manual and redistribution notices. The package installs an optional `Prism2-DHCP` template and leaves credentials and connection startup to the user. [Prism2 2.9 source and binaries](https://se.aminet.net/driver/net/prism2v2.lha)

The `cnet` entry owns the standard 68020+ SANA-II driver 1.9 and its English guide. The `3c589` entry owns the 1.5 device and the archive's English manual at the installed `3c589.guide` path. Both use the shared `DEVS:Networks` drawer. The separately catalogued `pccard` entry supplies the library used by 3c589. [cnet archive](https://se.aminet.net/driver/net/cnetdevice.lha) [3c589 archive](https://se.aminet.net/driver/net/3c589.lha)

Amiga Explorer maps the literal `Programs/Amiga Explorer` drawer and six files. Cloanto's original 10.0.2.0 Windows setup contained the same 68k AExplorer 10.0.0.0 and Setup.rexx 1.0 in both its x86 and x64 cabinets. The refreshed Windows installer and x86 MSI contain the same pinned x86 cabinet and Amiga files by SHA-256. Cloanto's 7.0.1.0 Windows setup supplies the exact stock README.TXT. The checked BCWB drawer, tool and project icons preserve the stock artwork and settings. Workbench opens the AExplorer icon with AUTO transport. Setup.rexx is the separate ARexx bootstrap for SER:. [Current Cloanto setup](https://cdn.cloanto.com/pub/amigaforever/amiga-explorer-10-setup.exe) [Legacy Cloanto setup](https://cdn.cloanto.com/pub/amigaforever/legacy/amiga-explorer-7-setup.exe)

DoMIME 1.0 matches the m68k command in DefIcons44. The shipped command looks up suffixes in Voyager-format `ENV:MIME.prefs` and can dispatch a project to a viewer. Workbench dispatch uses the separately owned WBStartEmu library. The stock installation contains no MIME.prefs or icon configured to use DoMIME. [DefIcons44 archive](https://se.aminet.net/util/wb/DefIcons44.lha)

asyncio.library 40.6 and its English help match the Aminet asyncioppc archive. The installed mixed library provides the 68020+ and WarpOS entry points. The installed EaglePlayer MPEG players, MUI GIFAnim.mcc reference it. Each consumer stays with its existing package. [asyncioppc archive](https://se.aminet.net/util/libs/asyncioppc.lha)

VirusZ III 1.04b uses the classic 68k executable, documentation, history and signature from the pinned Aminet archive. The Virus Help Team release dated 24 January 2026 supplies the bootblock checksum database and English help. Checked BCWB inputs preserve the four Workbench icons. The Directory Opus AntiVirus button references the installed executable through its existing configuration. [VirusZ archive](https://se.aminet.net/util/virus/VirusZ.lha) [Bootblock release](https://www.vht-dk.dk/amiga/vz/vhtvzboot.lha)

The shared xvs.library 33.49 and the English 33.42 readme come from the current and an archived Aminet release. VirusZ and Voodoo-X use the library. [xvs 33.49 release](https://ftp.fau.de/aminet/util/virus/xvslibrary.lha) [Archived 33.42 release](https://web.archive.org/web/20200808033709id_/https://aminet.net/util/virus/xvslibrary.lha)

Avalanche 4.1 replaces Voodoo-X as the ReAction archive frontend at `SYS:Programs/Avalanche`. The pinned release supplies the classic executable, AmigaGuide, readme and license. BCWB preserves the drawer and icon placement, keeps the archive tool artwork, and uses its standard drawer and document icons. The nine archive default icons, WBDock and the ToolsMenu Unarchiver entry open Avalanche. The Workbench tool icon enables extraction scanning through the installed xvs.library. The installed XAD and XFD packages supply archive and decrunch support. [Avalanche release](https://github.com/chris-y/avalanche/releases/tag/v4.1)

The xadmaster 12.1a Aminet archive supplies the exact 12.1 KEY 020 library, eight `xad` commands, external clients and English help. This release retains 12.1a; the 13.0 test build is deferred. The xfd 1.38 release supplies the exact xfdmaster 39.15 library, seven `xfd` commands, external depackers and English help. The release ZIP and installed hardfile spell two plug-ins `Libs/xad/__uae___R_A_W_` and `Libs/xfd/__uae___Ace_`. Each `X-Systems.TXT` maps to the same-named member of its respective archive. Checked BCWB inputs supply the shipped xad key and help icons. The English help drawers are shared with exe2arc and HackProPack. [xadmaster 68020 archive](https://se.aminet.net/util/arc/xadmaster020.lha) [xfdmaster 1.38 archive](https://se.aminet.net/util/pack/xfdmaster.lha)

LhA 40.69 uses Thomas Richter’s 68000-compatible executable and guide. Arguments containing a path separator match the full archive path by default. The rewrite does not support the old -w option or -lh2- and -lh3- compression formats. Applying the published Y2K patch to the registered LZX 1.21r 68000/68010 member reproduces the stock executable. The host build uses the checked BCWB binary and the exact English guide and public keyfile from Aminet. The separately catalogued xadmaster client owns `Libs/xad/LZX`. [LhA 40.x release](https://mviess.de/amiga/lha/en/) [LZX 1.21r archive](https://se.aminet.net/util/arc/lzx121r1.lha) [Matching LZX Y2K patch](https://se.aminet.net/util/arc/LZX121r_pch.lha)

The DISK-Masher 1.11 TURBO GENERIC command matches the executable unpacked by the original SDS Software self-extractor. The host build uses the checked BCWB copy. The shipped Directory Opus configuration calls all three commands, and TSgui can call DMS for disk-image operations. The shared LhA, lharc and LZX Workbench project defaults open Voodoo-X and the DMS default opens TSgui. [DMS 1.11 self-extractor](https://se.aminet.net/util/arc/dms111.run)

Zip 2.32 uses the generic 68K MEDIUM_MEM executable and English manual from Aminet. When TZ is unset, it warns that UTC times cannot be used; configure TZ for the user’s actual time zone if needed. UnZip 5.42 uses its pinned Aminet executable and documentation. UnRAR 6.11 uses the full AmigaOS 2/3 build, requires ixemul.library 48 and at least 4 MB RAM, and includes the publisher documentation and license notices. The older 3.4.3 readme remains for context. Directory Opus's Archive bank invokes Zip for creation and the ZIP and RAR filetype actions call the extractors. The shared Workbench ZIP default opens Voodoo-X. The installer harness runs its own byte-identical UnZip helper from `Reference:` before `C/unzip` is installed. [Zip 2.32 archive](https://ftp.fau.de/aminet/util/arc/ZIP232.lha) [UnZip 5.42 archive](https://se.aminet.net/util/arc/unz542xA.lha) [UnRAR 6.11 archive](https://github.com/mplpl/unrar_amiga/releases/tag/6.11)

The native Amiga tar command matches the single member of Aminet's tar archive. UnTAR 37.1 uses the matching 68020+ build and can unpack plain and gzip-compressed TAR files. The ADE gzip 1.2.4 archive contains a pinned TAR with the exact command and English guide. The gzip executable needs ixemul.library 47 or later, which stock BCWB lacks. Directory Opus calls tar and gzip for the two filetypes. TSgui can call gzip for floppy images, while the shared Workbench GZIP default opens Voodoo-X. [Amiga tar archive](https://se.aminet.net/util/arc/tar.lha) [UnTAR 37.1 archive](https://se.aminet.net/util/arc/UnTAR_MH.lha) [ADE gzip 1.2.4 archive](https://se.aminet.net/dev/gg/gzip-bin.lha)

The AmigArc 0.23 entry uses the exact 68k command and SEA ARC 4.3 manual. The UnARJ 2.41 port 1.04 entry uses the optimized UnARJ.030 build and the original English 2.41 manual. Zoo 2.10 uses Olaf Seibert's 52,716-byte Amiga port from the pinned LZH. Directory Opus supplies all three sets of filetype actions. The Workbench unarchiver routes through Voodoo-X and XAD. [AmigArc archive](https://se.aminet.net/util/arc/arc.lha) [UnARJ 1.04 archive](https://se.aminet.net/util/arc/UnARJ241_104.lha) [Zoo 2.10 archive](https://se.aminet.net/util/arc/zoo2-10.lzh)

The exe2arc 1.5 and HackProPack 1.00a entries reuse the exact command and English help members from the pinned XAD and XFD releases. The checked BCWB exe2arc project icon opens its help in More. Lh 1.8 uses the authors' runtime library and English manual from Fred Fish disk 436. The shared help drawers remain with XAD and XFD, and the XPK LHLB plug-in uses the installed lh.library. [xadmaster archive](https://se.aminet.net/util/arc/xadmaster020.lha) [xfdmaster archive](https://se.aminet.net/util/pack/xfdmaster.lha) [Fred Fish disk 436](https://se.aminet.net/misc/fish/fish-0436.lha)

The PowerPacker and PPLoadSeg020 entries use four stock-matching members of Kev Harrison's 68020+ archive. PowerPacker identifies as 37.8 on disk and reports 37.7 in the loaded Exec base. PPLoadSeg020 39.1 is installed with mask 2 and the stock startup scripts contain no invocation. The XPK 5.2 entry owns the master, the English guide and all 25 plug-ins under the shared `Libs/compressors` drawer. The XPK user release supplies 18 files, Crunch-Mania supplies CRM2 and CRMS, and the BetterWB Bonus disk supplies the other seven plug-ins. LHLB uses the separately catalogued Lh 1.8 library, and XPK can dispatch foreign data to xfdmaster when the caller enables it. [PowerPacker and PPLoadSeg020](https://se.aminet.net/util/libs/pplib020.lha) [XPK user release](https://se.aminet.net/util/pack/xpk_User.lha) [Crunch-Mania](https://se.aminet.net/util/pack/CrMv191t.lha) [BetterWB Bonus disk](https://raw.githubusercontent.com/henrikstengaard/betterwb-package/9a2d320d9cc4bb19c5895dc71988148010e1de0f/package/BetterWB3.zip)

Thomas Richter's `disassembler.library` 40.12 and its English autodoc match the pinned DisLib release. VirusZ uses the public disassembly vectors in its Bootblock Lab and Memory Monitor when enabled. The library can also validate addresses via the optional mmu.library. [DisLib release](https://se.aminet.net/util/libs/DisLib.lha)

Thomas Schwarz's `CrM.library` 4.30 and its English guide match Crunch-Mania 1.91t. EaglePlayer's Crunch-Mania support and XPK's CRM2 and CRMS plug-ins use the shared library. The plug-ins retain their xpkmaster ownership. WHDLoad owns its Patcher copies. [Crunch-Mania 1.91t](https://se.aminet.net/util/pack/CrMv191t.lha)

The Gui4Cli update supplies the 3.8.5 interpreter, its `Gui` launcher and the English readme. The bundle installs both commands in `C:` and leaves GUI scripts to callers. [Gui4Cli update](https://se.aminet.net/dev/gui/gui4cli-update.lha)

The standalone `gtlayout.library` 47.2 archive supplies the optimized 68020-and-later member. The installed MagicMenuPrefs 2.35 editor uses the shared library and retains its own MagicMenu icon and profile. [GTLayout 47.2](https://ftp.fau.de/aminet/dev/gui/gtlayout.lha)

ReqTools 2.9 supplies `reqtools.library` 38.1436. Copper-Demon, FileX, VirusZ and ADF2FMS use the shared library for requesters. The distribution carries their own configuration and icons under their respective paths. [ReqTools user archive](https://se.aminet.net/util/libs/ReqToolsUsr.lha)

`parm.library` 13.6 matches the exact 68k library bundled with the pinned WBRun 2.2 fix for BrowserII 3.03. WBRun opens the shared library to dispatch Workbench startup arguments. The stock AmigaOS `C:WBLoad` and `workbench.library` provide separate Workbench launch services. [WBRun fix](https://aminet.net/util/cli/WBRun_fix.lha)

The AIAB r10.7 beta 9 archive supplies the exact 68k `screennotify.library` 1.2. The original standalone 1.2 archive remains a source lead. WBDock, NewMeter and Copper-Demon use the shared library for Workbench screen changes. [AIAB release](https://lilliput.amiga-projects.net/AIAB.htm)

PM 37.8 uses the exact Michael Sinz CPU load monitor and English help preserved in FUNET's historical archive. The checked BCWB icon preserves the installed artwork. The program starts in Workbench context from `SYS:Tools/Commodities`. [PM 37.8 archive](https://ftp.funet.fi/pub/amiga/utilities/system/PM-37.8.lha)

AmigaKeyRemapper 1.1 uses the exact m68k executable and English readme from Aminet. The shipped readme documents manual activation, and the installed command takes its protection from the archive. [AmigaKeyRemapper archive](https://se.aminet.net/util/misc/amigakeyremapper.lha)

Copper-Demon 3.2 uses the same Aminet executable for the active and optional Workbench tools. Aminet also supplies the guide and active presets. Checked BCWB inputs supply the icons and customized preferences, including the optional Enable and Disable overlays. The AGA effect uses the Workbench palette. ReqTools and ScreenNotify are independent shared packages. [Copper-Demon archive](https://se.aminet.net/util/wb/Copper-Demon.lha)

CopyIcon 44.4 uses PeterK's modified 68000 and Workbench 3.0+ executable from the pinned IconLib bundle. The standalone Aminet 44.4a release supplies its English documentation. The checked BCWB tool icon preserves the installed fallback bitmap, position and settings. It contains the same decoded ColorIcon artwork and tooltypes as PeterK's bundled tool icon. [PeterK's IconLib bundle](https://se.aminet.net/util/libs/IconLib_46.4.lha) [CopyIcon 44.4a](https://se.aminet.net/util/wb/CopyIcon44.lha)

ProcessIcon 1.21 and its English readme with the 1.19 header both match Dirk Stoecker's Aminet archive. Directory Opus owns its **Icon Info** action and the helper it uses to start external commands. Both icon tools take their protection from their archives. [ProcessIcon archive](https://se.aminet.net/util/wb/ProcessIcon.lha)

BenchTrash uses the ReAction executable and English guide from Thomas Richter's 1.80 Aminet release. The checked BCWB startup icon preserves the configured delete mode, confirmation requester and icon placement. Workbench starts the tool from WBStartup. The shared default trashcan icon remains with the stock payload. [BenchTrash release](https://ftp.fau.de/aminet/util/wb/BenchTrash.lha)

The additional printer drivers own 58 executable files and the installed metadata of the shared Devs/Printers drawer. Six exact 68000 builds come from Aminet, and 52 files come from the pinned BetterWB Bonus ZIP, which matches the ZIP carried on Gulliver's published Bonus ADF. The printing icon overlay owns 80 SHA-256-checked BCWB inputs, including icons for 15 unchanged AmigaOS drivers, the two Printers drawers, the three printing preferences editors and InitPrinter and PrintFiles. AmigaOS supplies those editor and tool binaries, printer.device and the original drivers. [BetterWB source bundle](https://lilliput.amiga-projects.net/Files/BetterWB.zip) [Aminet printer driver directory](https://se.aminet.net/driver/print/)

The BCWB Workbench settings entry owns the saved native preferences, TextEdit settings and shared pattern assets. Its active WBPattern configuration and Copper-Demon’s optional Enable preset refer to the same Copper ILBM. ClassicWB OS39 supplies those exact image bytes and the ClearRAM script called by the Directory Opus button bank. The Directory Opus entry owns the script and its companion icon. LhA uses the exact BetterWB LHAOPTS setting. [ClassicWB OS39 conversion](https://github.com/henrikstengaard/classicwb-os39-package/releases/tag/28.2.1)

The shared Workbench icons entry preserves the serialized disk, drawer, application and default icons, including the RAM Disk icon linked at boot. The AmigaOS executable streams retain their existing ownership. Separate entries track the English help and ProcessFile.rexx 0.23. BestWB supplies the Boards and MMU guides, the Installer 43.3 archive supplies the ESCOM Installer guide, and the checked BCWB source preserves the Native 40.5 readme. The DefIcons44 archive supplies Processfile, which dispatches local text to MultiView through ARexx. [BestWB](https://lilliput.amiga-projects.net/BestWB.htm) [Installer archive](https://se.aminet.net/util/misc/Installer-43_3.lha) [DefIcons44 archive](https://se.aminet.net/util/wb/DefIcons44.lha)

The BCWB startup entry owns the customized startup sequence and user-startup, the shared S drawer metadata and its icon, and the overlay icons for MenuTools and ClickToFront. The stock installer backs up the native startup scripts and icon.library, moves the native datatype classes, relocates MenuTools and ClickToFront, and clones System/Installer into C:. It copies the release help and icon from beside the installer. The distribution verifier checks those operations against the clean disk, including the literal rename from S/Startup-Sequence to the backup before the BCWB overlay adds S/Startup-sequence. The package entries for FBlit, FText and FullPalette retain source ownership while the stock installer applies `PROTECT +e`.

### Optional picture datatypes

The FAXX, FAXX-CAT, FAXX-CATFORM, LJPG, NAIL and SVG descriptors register optional formats. Install the complete author packages for their runtime classes. The author requires each package to retain all its parts when redistributed. SVG here is the SuperView Graphics format.

In the AmigaOS 3.2.2.1 WinUAE checks, the author classes displayed FAXX and SuperView SVG. The author's lossless JPEG sample displayed with the LJPG class after isolating it from the shipped JFIF descriptor. The akNAIL class opened successfully and image decoding awaits an ImageFX thumbnail fixture.

## Build on Windows

Run from the repository root in PowerShell. Use Python 3.12 or newer and Windows `tar.exe` with LhA support. SnoopDos, EaglePlayer, MUI, DTView2, WBDock, ViNCEd, ToolsMenu, Personal Paint, ILBM, JFIF, Targa, TIFF, fixiff, XCourier, XEN, XHelvetica, TTEngine, FileX, JanoEditor, SimpleFind, ABackup, SuperDuper, ReOrg, TSgui, TransADF, UnADF, rawread, FMSsys, fmsdisk, PFS3AIO, SCSIMounter, pccard, CardPatch, CardReset, EjectADF, AmiNetXDuo, prism2, cnet, 3c589, Amiga Explorer, DoMIME, asyncio, VirusZ, xvs, Voodoo-X, xadmaster, xfdmaster, LhA, LZX, Zip, UnZip, UnRAR, Zoo, exe2arc, HackProPack, DisLib, AmigaKeyRemapper, BenchTrash, NewMeter and the additional printer drivers also need 7-Zip on PATH or installed in the standard Windows program directory. WHDLoad and WHDLoadCD32 need the Amiga LZX CLI (tested with v0.1.5) as `lzx.exe` on PATH. [Amiga LZX CLI releases](https://github.com/bitplane/amiga-lzx/releases/tag/v0.1.5)

Install the pinned Python dependency in a local virtual environment.

```powershell
python -m venv tmp/package-venv
$python = 'tmp/package-venv/Scripts/python.exe'
& $python -m pip install -r tools/package-requirements.txt
```

Place the archive files named in the package JSON in a local input directory. Each manifest contains the download URLs and SHA-256 values. The example uses the existing reference archives under `tmp/baseline`.

DeliTracker uses the 2.34 executable update and the full 2.32 archive. The manifest pins the inner LhA files under `nestedArchives`. Each record names its parent archive, member path, and SHA-256. Amiga Explorer uses the same mechanism for each Cloanto setup, its x86 MSI, and that MSI's cabinet. The builder verifies and extracts the pinned members in dependency order. The monitor drivers and DOSDriver mountlists use BestWB's pinned ADF to read its nested ZIP. The ZIP entry lists the members to extract so unrelated Amiga filenames such as AUX.info need no Windows representation. A self-extracting release can set `payloadOffset` to the first byte of its embedded archive. The builder verifies the full release hash before extracting that payload and checking the selected members.

```powershell
& $python tools/package.py build directory-opus --archives tmp/baseline/directory-opus --output tmp/packages/directory-opus.hdf
& $python tools/package.py build fblit --archives tmp/baseline/fblit --output tmp/packages/fblit.hdf
```

Builds check the archive and file hashes and produce a WinUAE transport hardfile. Use a new output filename for each build or remove the old build output before rebuilding.

The builder selects long-name FFS (DOS\7) when an installed path component exceeds 30 characters. UnRAR uses this for `unrar-3.4.3-68k-amigaos-bin.readme`. Mount that transport on a system with long-name FFS support and install onto a volume that supports the same filename.

## Install and verify in WinUAE

Boot a disposable AmigaOS 3.2.2.1 hardfile. Mount one package hardfile at a time as a read-only, non-bootable WinUAE hardfile with 32 sectors, one surface, two reserved blocks, and 512-byte blocks. Run this in the Amiga Shell:

```text
Execute BCWB-Package:Install
```

The installer uses `COPY CLONE` for files and `COPY ALL CLONE` for package-owned drawers. Close WinUAE to flush the destination hardfile before verifying from PowerShell.

```powershell
& $python tools/package.py verify directory-opus --hardfile 'F:/path/to/disposable-installed.hdf'
& $python tools/package.py verify fblit --hardfile 'F:/path/to/disposable-installed.hdf'
```

Verification checks installed paths, file contents, protection bits, and comments. A package hardfile and a development ZIP install both set the values recorded in the manifest.

### Amiga protection and comments

The `protection` and `comment` of each file come from the package's upstream archive. Where the archive holds no Amiga flags (PC-made ZIPs, Unix-made LhA files and BCWB's own files), a hunk executable or library is runnable (mask 0) and everything else is not (mask 2). Do not type these values by hand. The tool writes and checks them, and needs `lsar` from The Unarchiver on `PATH`.

```powershell
& $python tools/amiga_metadata.py report --archives $archives
& $python tools/amiga_metadata.py apply --archives $archives --package fblit
& $python tools/amiga_metadata.py check --archives $archives
```

When an archive value is wrong for BCWB, set the value you need in the manifest entry and add a `protectionReason` that says why, for example `"protectionReason": "Shell script run by name; needs the script bit."`. `apply` leaves such entries unchanged. The `--keep-runnable` option records this reason for any file that would otherwise stop being runnable.

A development ZIP build takes the flags and comments from the manifests in two ways.

Each payload file's ZIP entry stores its flags so that Amiga UnZip 5.42 restores them:

| `protection` | ZIP entry |
|---|---|
| `0x00` | Unix host, mode 755 |
| `0x02` | Unix host, mode 644 |
| `0x01`, `0x08`, `0x20`, `0x22`, `0x40`, `0x42`, `0x80` | Amiga host, the mask in the upper 16 bits of the external attributes |
| anything else | Unix host, mode 644; the installer always sets these flags |

The builder also replaces these lines in `src/BestClassicWB/BCWB` with generated commands (see [accented names](#accented-names) for the third, `; BCWB:LEGACY-NAMES`):

- `; BCWB:FLAG-CHECK`, before the payload copy, reads one unpacked file of each protection class with `List` and notes whether the flags are wrong. The builder's `FLAG_SENTINELS` names those files and fails the build if one is missing or has another mask.
- `; BCWB:CATALOGUE-PROTECTION`, after the copy, always sets the file comments with `FileNote` (UnZip restores them only with `-N`) and runs `Protect` for masks the ZIP cannot carry. Only when the check failed, it also runs `Protect` on every catalogue file and drawer, including parent drawers that no manifest declares.

The source ledger records the number of commands in each part, the sentinels and the files whose masks the ZIP cannot carry. To get the expected disk for a release gate after a protection change, apply the manifests to a copy of an earlier install:

```powershell
& $python tools/amiga_metadata.py expected-disk --installed "$review/previous.hdf" --output "$review/expected.hdf"
```

Reference disks installed before these values came from the archives no longer match the catalogue. Use a fresh install of the current development ZIP as the new reference.

### Accented names

A manifest path is the name the Amiga gets, spelled correctly in ISO-8859-1: the checkout name for BCWB's own files, and for archive files the member's name as the archive stores it. AmigaOS looks for catalogs in drawers named like its languages, such as `español`, `français`, `português` and `türkçe`.

A development build stores ZIP entry names as ISO-8859-1 bytes without the UTF-8 flag, which Amiga UnZip 5.42 writes unchanged. A name outside ISO-8859-1, or with a character from U+0080 to U+009F, fails the build. Python's `zipfile` always writes UTF-8 names, so the builder overrides the private `ZipInfo._encodeFilenameFlags()`, and reads shipments with `metadata_encoding="latin-1"`.

The 2.x ZIPs stored UTF-8 names, so those installs have names such as `espaÃ±ol`. The builder replaces `; BCWB:LEGACY-NAMES` in the installer, after the payload copy, with commands that delete the old files and then the old drawers, deepest first. A drawer that still holds other files stays. The list comes from the catalogue. The installer expects a clean system: started from its icon over an earlier install, it stops at the first backup `RENAME`, because the backup already exists. The cleanup therefore runs only where the script gets that far, such as under a higher `FailAt`.

The stock 2.1.12 build keeps the old names. `tools/fix_installed_names.py` renamed the manifest paths once; it changes nothing on the current catalogue.

A manifest can mark a drawer with `"shared": true` to verify its metadata and listed files while allowing other owners' entries inside it. Timestamps and full system startup behavior need separate tests. Use these builds locally while the release packaging format is being evaluated.

## Rebuild from the archive cache

Use the [Windows build setup](#build-on-windows) and run from the repository root in PowerShell. Copy `tmp/baseline/distribution-archives/` from the machine with the verified cache and place the published `BestClassicWB-v2.1.12.zip` beside it under `tmp/baseline/`. Keep a copy of both with the corresponding Git commit. The builder extracts and verifies nested archives from their pinned parents during the build.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BestClassicWB-v2.1.12.zip'
$output = 'tmp/development/BestClassicWB.zip'
& $python tools/distribution.py build --development --stock-zip $stock --archives $cache --output $output
```

The build reads local inputs and works offline once the cache and tools are in place. It checks the stock ZIP SHA-256 (`e6bc79df8caf0c1fe559d34bc05a626f29b833e9aaa7e710e65514b56352e5d9`), the archive pins, and the assembled file hashes. It writes the ZIP and a sibling `BestClassicWB.sources.json` source ledger. Choose an unused output path for both files on each run.

To check the cache or download missing entries, run the following command separately. It checks existing files and contacts upstream only for a missing archive. If a local file fails verification, move it out of the cache and restore the exact pinned copy. If the publisher has replaced a download, recover the pinned bytes from a backup or review the replacement and its extracted files before changing the manifest.

```powershell
& $python tools/update_report.py fetch-pinned --archives $cache
```

For the discovery and cache refresh on the 2.2.0 payload, `(Get-FileHash $output -Algorithm SHA256).Hash` should match the published 2.2.0 digest `e4ec5c59882287fbea8f6484922a75e068f1bd7c1f40625d8bfd30dcae8e6143`. Use the source ledger to trace file content when building a checkout with payload changes. Follow the [release gate](#prepare-a-verified-release) for release validation in WinUAE.

## Rebuild the full 2.1.12 distribution

Use a checkout with the 2.1.12 payload and matching manifest pins. Keep a copy of the published 2.1.12 ZIP, the vanilla AmigaOS 3.2.2.1 hardfile, and a stock-installed reference hardfile locally. Use the stock ZIP and archive cache for that checkout. The published ZIP supplies the exact path layout and ZIP metadata. The catalogue supplies every BCWB_Files payload member from pinned archives or checked BCWB sources. The checkout supplies the installer and other top-level release assets. The builder verifies every assembled file against the published release.

```powershell
& $python tools/distribution.py build --stock-zip $stock --archives $cache --output tmp/rebuilt/BestClassicWB.zip
```

The builder writes the ZIP and a `.sources.json` ledger containing each file's source and SHA-256. It preserves the stock installer so relabeling, backups, moves, removals, and protection operations follow the original sequence.

In WinUAE, boot a fresh copy of the vanilla hardfile. Mount the rebuilt ZIP and an Amiga UnZip tool using a read-only host directory, extract it in the guest, and run the stock `BCWB` script from its extracted drawer. Reboot into Workbench and close WinUAE before comparing. Pass your own clean, stock-installed, and rebuilt hardfile paths.

```powershell
& $python tools/distribution.py verify-install --clean 'F:/path/to/vanilla.hdf' --stock tmp/baseline/BCWB-v2.1.12-installed.hdf --installed 'F:/path/to/rebuilt-installed.hdf' --ledger tmp/rebuilt/BestClassicWB.sources.json --report tmp/rebuilt/installed-parity.json
```

The comparison covers volume label, literal paths, contents, protection masks, and comments. Its ownership report accounts for added and changed files and drawers, records the clean origins of installer effects and literal removals, and checks for overlap in final ownership. Modification timestamps are excluded from parity because repeated stock installations produced different times.

## Build a local development ZIP

For local installer and package changes, run the build with `--development`. The published ZIP supplies the path layout and entry attributes, except for the host system and external attributes of payload files, which follow the [manifest flags](#amiga-protection-and-comments), and the encoding of [accented names](#accented-names). The current checkout and package digests supply the installer and payload bytes. Install on a disposable vanilla disk and compare the closed disk against the expected development changes. Use `verify-install` on the 2.1.12 baseline branch for stock reproduction.

After a fresh install from a release ZIP, cold-boot from the installed disk alone and compare the closed disk against the expected complete inventory, including protection bits and comments. On a separate copy, launch each affected application through the entry point users rely on, such as a dock button, Workbench icon, Shell command or startup entry. For accelerator-specific checks, use the saved Blizzard 1230 IV profile.

A development-only file can use `developmentZipTemplate` in its catalogue entry. Name a stock file in the same drawer as the template for the remaining ZIP attributes and track the added payload under `src/BestClassicWB/BCWB_Files`. The builder verifies the tracked bytes against the entry's pinned source and records the template in the source ledger.

Use `developmentZipRenameFrom` when a development payload renames a stock file or moves it into an existing stock drawer. The stock path supplies the remaining ZIP attributes and the rebuilt ZIP contains the new path.

List stock payload paths to omit from the development ZIP in the package's `developmentZipRemovals` array. Use installed paths relative to `SYS:` and remove the corresponding tracked files.

Windows reserves the filename `AUX.info`. Check out the Storage DOSDriver icon as `Storage/DOSDrivers/AUX_.info`. The distribution builder maps that source to `Storage/DOSDrivers/AUX.info` in the ZIP and HDF. Keep the separate `__uae___AUX_info` file under its literal name.

Declare a new drawer in the package's `directories` list and give it a `developmentZipTemplate` naming a stock drawer whose ZIP attributes can be reused. Declare each new parent drawer, including empty drawers. The builder emits the drawer into the ZIP and records its ownership and template in the source ledger. Files inside declared new drawers still need tracked payload bytes and a stock file template. The file template can come from an existing drawer. The installer applies the manifest's Amiga protection and comments to the new drawers and their files after copying the ZIP payload. New files also carry their flags in their ZIP entries.

For a file-to-drawer or drawer-to-file change in the full ZIP, list the old path in `developmentZipRemovals` and declare the new entry with a template of its new type. A removed stock drawer requires an explicit removal or move for each former member. New names must be writable in ISO-8859-1.

Use the [cache rebuild command](#rebuild-from-the-archive-cache) to build the development ZIP.

## Prepare a verified release

Follow the [stable release runbook](../docs/Release-Runbook.md) for the full Bash procedure, including upgrade tests and post-publication checks. The PowerShell examples below also cover the initial baseline and fresh-install boundaries.

Start with a clean checkout and full tag history. Run `pnpm install --frozen-lockfile`. Use a Linux build environment with Make, a host C compiler, Docker, libarchive, the Python package environment and the image named in `native/BCWBUpdate/gcc-image` available locally. The native build and LHA writer use this image with networking disabled. Run `make -C native/BCWBUpdate check`, `node --test tools/test_release_asset.mjs` and `& $python -m unittest discover -s tools`.

Calculate the stable version before building. The pinned semantic-release commit analyzer and version logic run locally against HEAD. Keep the Git history and inputs fixed through verification.

```powershell
$verifiedCommit = git rev-parse HEAD
$version = node tools/release_asset.mjs version
if ($LASTEXITCODE) { throw 'No verified release version' }
$work = 'tmp/development'
New-Item -ItemType Directory -Force $work
node tools/release_asset.mjs notes "$work/notes.md"
& $python tools/distribution.py build --version $version --output "$work/BestClassicWB.zip"
& $python tools/distribution.py build-hdf --version $version --output "$work/BCWBInstall.hdf"
```

Install each asset on its own clean AmigaOS 3.2.2.1 disk copy in WinUAE. Cold-boot with the installer media detached and record affected launch checks on a separate copy. Set `$clean` to the untouched OS hardfile and `$review` to the local folder containing these files.

| File | Contents |
| --- | --- |
| `BestClassicWB.zip` | Exact package-built ZIP installed in the guest |
| `BCWBInstall.hdf` | Exact installer HDF mounted in the guest |
| `expected.hdf` | Independently verified closed hardfile with the approved expected inventory |
| `installed-from-zip.hdf`, `installed-from-hdf.hdf` | Closed hardfiles from the respective installs and cold boots |
| `runtime.md` | WinUAE smoke results covering the affected entry points and profiles |

Run the local release gate for each asset. The installed filesystems must match the independent reference by volume label, path, type, content, protection, and comment.

```powershell
& $python tools/release_gate.py --zip 'tmp/development/BestClassicWB.zip' --tested-zip "$review/BestClassicWB.zip" --reference "$review/expected.hdf" --installed "$review/installed-from-zip.hdf" --runtime-evidence "$review/runtime.md" --output 'tmp/development/zip-verification.json'
& $python tools/release_gate.py --hdf 'tmp/development/BCWBInstall.hdf' --tested-hdf "$review/BCWBInstall.hdf" --reference "$review/expected.hdf" --installed "$review/installed-from-hdf.hdf" --runtime-evidence "$review/runtime.md" --output 'tmp/development/hdf-verification.json'
```

### Build and verify the updater assets

For the first supported release after 2.4.0, use `--baseline`. This produces an inventory and an enabled catalogue with an empty release sequence. Keep the candidate and private review diff in separate new paths under `tmp/`.

```powershell
$common = @('--version', $version, '--zip', "$work/BestClassicWB.zip", '--zip-report', "$work/zip-verification.json",
    '--hdf', "$work/BCWBInstall.hdf", '--hdf-report', "$work/hdf-verification.json",
    '--clean', $clean, '--installed', "$review/expected.hdf", '--ledger', "$work/BestClassicWB.sources.json",
    '--candidate', "$work/candidate", '--diff', "$work/diff.json")
$sequence = @('--baseline')
& $python tools/update_release.py build @common @sequence --notes "$work/notes.md"
# Review diff.json, the inventory and the catalogue.
& $python tools/update_release.py verify @common @sequence
```

For each **successor**, download the previous stable release's `BCWB-Inventory.json` and the [current catalogue](https://raw.githubusercontent.com/kouts/best-classic-wb/updates/catalogue.json). Compare the inventory with the release asset digest and confirm the catalogue history. Replace `$sequence` above with the following arguments using both reviewed lowercase SHA-256 digests. Append `--fresh` only for an explicitly reviewed fresh-install boundary. This preserves the history without generating an incoming archive.

```powershell
$sequence = @('--previous-inventory', "$review/BCWB-Inventory.json", '--previous-inventory-sha256', $inventoryDigest,
    '--previous-catalogue', "$review/catalogue.json", '--previous-catalogue-sha256', $catalogueDigest)
```

For an **ordinary update**, the build creates a single adjacent LHA. Supply repeatable AmigaDOS scripts with `--pre-install` or `--post-install` on build when needed. Review the diff, test that exact LHA on clean and customized copies of the previous release, and add these arguments to the verification command.

```powershell
& $python tools/update_release.py verify @common @sequence --clean-upgraded "$review/clean-upgraded.hdf" --clean-evidence "$review/clean.json" --custom-upgraded "$review/custom-upgraded.hdf" --custom-expected "$review/expected.json" --custom-evidence "$review/custom.json"
```

The custom expectations use the target inventory format. List every managed path in either release, with `{"path":"...","type":"absent"}` for removals. Include unrelated files and drawer icons that must survive. Each scenario's JSON evidence contains `schema` (1), `updateSha256`, `installedSha256` for the closed disk, `expectedSha256` for the candidate inventory or custom expectations, nonempty `notes` and a `checks` object. Record `coldBoot` and `affectedSoftware` for the clean copy. Record `coldBoot`, `preservation`, `backup`, `retry` and, with scripts, `hooksRepeat` for the custom copy. All recorded checks must be true.

### Stage and publish

```powershell
node tools/release_asset.mjs stage $verifiedCommit "$work/BestClassicWB.zip" "$work/zip-verification.json" "$work/BCWBInstall.hdf" "$work/hdf-verification.json" "$work/candidate"
node tools/release_asset.mjs verify $version
git add -A -- release/
```

Include only the two installers, manifest, inventory, catalogue and the current incoming LHA if required. Keep hardfiles used as evidence, source ledgers, verification reports and the candidate workspace private.

The main workflow compares the staged version with semantic-release and checks the previous release before publishing. It uploads the installers, managed inventory and applicable update to GitHub Releases. After confirming the asset digests it updates `catalogue.json` on the `updates` branch, preserving the current emergency switch, message and Service Pack number. A conflicting catalogue edit stops the write. Retry a failed catalogue refresh by dispatching the workflow on the same verified main revision. An identical sequence requires no new write.

To prepare an offline Service Pack, run `tools/update_series.py --catalogue CATALOGUE --archives DIRECTORY --destination OUTPUT_DIRECTORY` with the original published update files. Review the output and record its new pack number in the catalogue when issuing the pack.

## Update a local package

Run bcwb-update.cmd from the checkout root after setting up the package virtual
environment. The updater runs locally and can be used without an agent.
In Git Bash on Windows, use `./tmp/package-venv/Scripts/python.exe tools/bcwb.py` with the same subcommands.

~~~powershell
.\bcwb-update.cmd check
.\bcwb-update.cmd check benchtrash --json
.\bcwb-update.cmd prepare benchtrash
.\bcwb-update.cmd verify benchtrash
.\bcwb-update.cmd apply benchtrash --issue 'reference to the reproduced bug'
~~~

The check reads every package manifest by default. Pass package IDs or repeat
`--package ID` to check a subset. A manual entry prints the review URL and
what to verify. Historical links document the shipped version
or point to the parent bundle to inspect. The check continues through individual
source errors and reports any unconfigured entries. JSON includes every selected
entry. The command exits with status 1 if any selected source fails. Use the
existing archive audit separately to check pinned archive integrity.

Run `check tar copyicon amiga-explorer --json` to compare those shipped files
with their current downloads. The check uses the installed file mapping in
each manifest. When the archive hash changes, it follows the mapped members,
checking each nested archive against its pin. For Amiga Explorer it follows
the current installer through the x86 MSI and its cabinet to compare
`AExplorer` and `Setup.rexx`. The shipped readme comes from a separate legacy
installer.

`same_payload` confirms the files match, and `archiveChanged` shows whether
the outer archive changed. `payload_changed` identifies the files to review.
`check_failed` reports a download, extraction or member mapping problem.
File comparisons provide evidence for review. Automatic preparation still
requires a verified newer release.

Preparation downloads the latest selectable version, or confirms it matches
--version. It verifies a publisher SHA-256 when provided, records the downloaded
hash, and checks that every mapped member in a simple single-archive candidate is
present exactly once with the expected spelling. If the archive layout changes or
the package needs a more complex mapping, supply a complete reviewed manifest and
its pinned archives.

~~~powershell
$fixture = 'tmp/baseline/update-candidates/benchtrash-1.80'
.\bcwb-update.cmd prepare benchtrash --manifest "$fixture/candidate.json" --candidate-archives "$fixture/archives"
~~~

The staged directory contains candidate.json, proposal.json, review.md, the
archives, and candidate.hdf for a ready proposal. Automatic preparation takes
the protection and comment of each updated file from the new archive, and keeps
the values of entries with a `protectionReason`. Read the review and the exact
JSON diff before testing. An optional agent review can use those same files.
The proposal directory is printed after preparation. Use package@version with
verify or apply when a package has multiple proposals. Use --output during
preparation and --run during verification and application to work with a
different directory outside the tracked checkout or under tmp.

Copy the reference hardfile to installed.hdf in the staged directory and boot
that copy in WinUAE with candidate.hdf mounted read-only. Run
Execute BCWB-Package:Install, close WinUAE, detach the transport, and cold-boot
the copy. Test the affected route and record the results in runtime.md. Close
WinUAE before running verify. The command records complete inventory comparison
and binds it to the exact proposal, test disk, and notes. You can also pass
--installed and --runtime to use evidence stored elsewhere.

The local defaults can be overridden in tmp/updater/config.json. Paths can be
absolute or relative to the repository root. Omitted keys keep their defaults.

~~~json
{
  "reference": "tmp/baseline/post-parity-icon-followup/test.hdf",
  "stockZip": "tmp/baseline/BestClassicWB-v2.1.12.zip",
  "archiveCache": "tmp/baseline/distribution-archives",
  "runs": "tmp/updates"
}
~~~

Prepare, verify, and apply use a clean checkout. If the commit, staged inputs,
reference, or verification evidence changes, prepare or verify the applicable
step again. The reference must match the current catalogue, so set `reference`
to a fresh install of the current development ZIP. Apply is explicit maintainer approval for the tested update and
requires a reproduced issue reference. It supports changed bytes at existing
archive-backed paths. Protection and comments may change with them when the new
values come from the archive or the content rule, and the development ZIP may
then differ in the installer's generated commands and in the flags stored in
those files' ZIP entries. Use the candidate
tools below for reviewed path or other metadata changes.

Apply builds and compares the ZIP in an isolated worktree. On success it switches
the current checkout to update/<package>-<version> (or --branch) and leaves the
manifest and payload changes unstaged. The development ZIP, source ledger, and
application record are in the proposal's build drawer. Candidate validation and
fresh-install release verification are separate steps. Follow the verified
release procedure before staging release assets.

## Check upstream inputs

```powershell
& $python tools/update_report.py report --output tmp/update-report.json
```

Use `--package` once per package ID to limit the report.

```powershell
& $python tools/update_report.py report --package benchtrash --package newmeter --package gamerunwb --package render --output tmp/update-report.json
```

The report records pinned archive integrity and release discovery separately. An `archive_changed` finding means the URL served different bytes. A `newer_release` finding compares a version published by the configured source against the catalogue's comparison version.

- BenchTrash reads the `Version:` header from its [Aminet readme](https://ftp.fau.de/aminet/util/wb/BenchTrash.readme) and compares it with version 1.80. NewMeter reads the [publisher's readme](https://thomas-rapp.hier-im-netz.de/downloads/newmeter.readme) and compares it with NewMeter 1.466. The report includes the candidate archive URL for review. Candidate file verification happens during preparation.
- GameRunWB checks [GitHub Releases](https://github.com/kouts/game-run-wb/releases). Add `--candidates tmp/update-candidates` to download the selected GitHub asset locally and compare its SHA-256 with the publisher digest when available.
- Unconfigured packages report `pinned_archive_check_only`. An ambiguous or unreadable version header reports `version_unverified`, and a failed request reports `check_failed`.

A rule with type `archive_link` scans a publisher page for a single HTTPS archive link on the same host. Its `assetPattern` matches the archive filename and captures a numeric version in a named `version` group. Both WHDLoad packages use this rule to select the versioned user LZX. Multiple matching links require review.

Directory Opus uses `prerelease_advisory` to find a beta newer than the pinned stable or prerelease version on the Directory Opus 4 project feed. It reports `prerelease_available` with a manual review link. Check 68k and configuration compatibility before preparing a beta candidate.

For `archive_member` rules, `updates.archiveUrl` may override the pinned archive URL for monitoring. It can name either a faster mirror whose complete archive SHA-256 matches the pin, or a verified live release channel whose archive has changed. In both cases the build pin remains unchanged and the checker compares exact monitored member hashes; live channels must also have evidence that they belong to the same publisher and product/version family. Changed member bytes require review.

When selected installed paths come from multiple pinned root archives, `updates.archiveUrls` may map each root archive filename to its verified monitoring URL. Each root is fetched once and reported separately; any changed installed member makes the aggregate result require review.

Some file comparisons watch preserved bundles such as AIAB or DefIcons44. They report the selected member's current bytes and can flag a change at the source URL. Discovery of a newly published archive under a different URL still requires a release feed or source research.

`updates.memberSources` can map a selected installed path to an alternate direct member in an already pinned top-level archive. The installed path and `pinnedMemberSha256` remain the shipped baseline. The checker reads explicitly mapped members even when the archive digest matches. A mapping may add `upstreamSha256` for the upstream source of a locally patched file or for a separately tracked public release, as with DMS and NewIconEmu. The report includes `upstreamMemberSha256` and returns `same_upstream` when the live member matches that reference. A mismatch returns `payload_changed` with a manual review link. `updates.monitorArchives` declares a discovery-only `{url, extractor}` source for explicit mappings without an archive baseline. These sources report a null pinned archive digest.

An `archive_member` rule can also report a `releaseAdvisory` alongside the primary file comparison. LhA, xadmaster and Voodoo-X use this to identify separate releases or development versions for compatibility review. The JSON result retains the file status and includes the advisory version and source. An unavailable or ambiguous advisory source returns `check_failed`.

The DMS live check uses the `sds_sfx` extractor. Put both `lsar` and `unar` on PATH. The checker lists the SDS archive and extracts the selected member as data. Use the command-line tools for Windows, or the `unar` package on Debian and Ubuntu. [The Unarchiver command-line tools](https://theunarchiver.com/command-line)

`github_advisory` checks GitHub's latest stable release and selects one asset matching `assetPattern`. For a newer release it reports `release_advisory` with the tag, version, asset link and compatibility review instructions. Candidate preparation begins after maintainer review. Use `comparisonVersion` and a full-match `tagPattern` with a named `version` group when release tags include dates or product text. Same and older versions retain their version status.

`aminet_successor_advisory` uses `url` for the Aminet directory, `baselineArchive` for the catalogue-relative archive path, and `archivePattern` for the filenames to inspect. It reads the sidecar readme for each matching sibling archive. A match needs a `Replaces:` header that names the exact baseline path, an `Architecture:` header that matches the configured family with an optional minimum OS version, and a matching `Author:` header when `authorPattern` is set. The check returns `release_advisory` with the matching archives and review links, `no_verified_successor` when no readme matches, or `check_failed` when a relevant readme is unavailable. An upload with a different filename pattern or a missing replacement declaration still needs manual discovery. The check reads metadata only.

Review candidates explicitly before adopting any update.

An optional `holdUpdates` list records a reason and either an exact release `version` or an installed `path` plus the candidate member's lowercase `sha256`. A matching candidate is reported as `held_update`; automatic version selection does not select held releases. In a multi-member check, a changed member without a matching hold keeps the overall `payload_changed` status, and matching holds appear in `heldMembers`. Other versions and hashes remain discoverable. Manually supplied candidate manifests still require independent review.

## Prepare a candidate update

Keep the candidate archives and a complete copy of the package manifest in a separate local folder. Set the candidate version and map selected archive members to installed paths. Record the SHA-256 of each archive and mapped file, and give every entry the Amiga protection and comment fields. A change that matches the value decided from the candidate archive needs no declaration. Set `publisherDigest` in a candidate archive record when the publisher provides one. List each newly created drawer in `directories`. The candidate manifest defines the complete proposed package, so an omitted baseline entry is reported as a removal.

```powershell
$candidate = 'tmp/baseline/update-candidates/benchtrash-1.80'
$reference = 'tmp/baseline/post-parity-icon-followup/test.hdf'
$pilot = 'tmp/baseline/package-maintenance/benchtrash-replay'
& $python tools/prepare_update.py benchtrash --manifest "$candidate/candidate.json" --archives "$candidate/archives" --reference $reference --output "$pilot/update-diff.json"
```

The preparer verifies the candidate bytes and compares the complete package map with a closed stock or development hardfile. Use the reference that matches the checkout’s package catalogue, and check staged manifests for BCWB changes made since they were prepared. The proposal records the reference disk’s SHA-256 and volume label. It reports path, content and Amiga metadata changes, changes to checked BCWB inputs, stock installer paths touched, and declared runtime dependency changes. Candidate manifests can list exact installed dependency paths under `dependencyChecks` with a Boolean `required` field. This checks path presence. Version and runtime compatibility are reviewed during candidate testing.

Protection and comment changes to files are accepted when they match the archive or the content rule, and the review records `Taken from the package archive` or `Content rule`. Other values, drawer metadata, and a change that drops a `protectionReason` need a declaration. Preserve the contents of existing Workbench `.info` files and other checked BCWB inputs, including settings. The command records differences under `guardedChanges` and blocks them unless the candidate manifest declares the exact change. For an intentional change, add an `intentionalChanges` entry with the literal installed path, the exact old and new values reported for the guarded fields, and a reason. Use `sha256` for an intentional content replacement. For example, an update that restores Shell execution could declare the following.

```json
{
  "intentionalChanges": [
    {
      "path": "Programs/Example/Example",
      "before": {"protection": 2},
      "after": {"protection": 0},
      "reason": "Restore Shell execution for the installed launcher."
    }
  ]
}
```

The command saves a `blocked` report and returns a failure status for an ownership conflict, a missing required dependency, or an undeclared, stale or mismatched guarded change. A `ready_for_review` report is a proposal for the next validation step. The declaration records review scope for staging. Adoption still requires explicit maintainer approval.

### Remove or move paths during an update

For a removal, the blocked proposal shows the old path, its entry type, Amiga metadata and file hash when applicable. Copy those exact `before` fields into an `intentionalChanges` entry, use an empty `after` object, and state why the path is obsolete. A move to a new name or drawer appears as an addition and an explicitly declared removal. For a case-only rename, the report shows the old and new literal paths. Renaming a drawer carries the path spelling of its unchanged children with it.

The installer recases parent drawers before their children, copies any new destination before deleting its declared predecessor, and removes children before their drawer. It stops on a copy or deletion error. Each deletion names one literal path. Shared paths, pattern-like names, delete-protected items and drawers with retained descendants block preparation. A drawer that contains an unexpected entry at install time stays in place. Start every trial from a disposable copy of the exact reviewed reference and compare the entire closed result.

For a file-to-drawer or drawer-to-file conversion, declare the exact old and new entry type, protection, comment, and file hash where applicable. Review each old child separately if a drawer becomes a file. The installer checks the current type, removes the reviewed old entries without recursion, then copies the replacement with its Amiga metadata. A retry recognizes the replacement type and preserves it while replaying the copy. A shared path, delete-protected source, or drawer with retained children blocks preparation. Start failed trials again from the reviewed disposable reference. Full uninstall remains deferred.

## Validate a candidate in WinUAE

Build an install transport from the staged candidate manifest, archives and proposal.

```powershell
& $python tools/candidate_update.py build benchtrash --manifest "$candidate/candidate.json" --archives "$candidate/archives" --reference $reference --proposal "$pilot/update-diff.json" --output "$pilot/candidate.hdf"
```

Boot a disposable copy of the reference hardfile with the candidate transport mounted read-only. Run `Execute BCWB-Package:Install` in the Amiga Shell. Close WinUAE, detach the transport, cold-boot the candidate hardfile, and close WinUAE again. Compare the closed candidate with the full expected inventory.

```powershell
& $python tools/candidate_update.py verify benchtrash --manifest "$candidate/candidate.json" --archives "$candidate/archives" --reference $reference --proposal "$pilot/update-diff.json" --installed "$pilot/installed.hdf" --output "$pilot/install-verification.json"
```

Both commands reproduce the reviewed proposal from the same reference disk and staged inputs. Existing commands can still use `--stock`. The JSON fields `stockImage` and `stockToInstalled` retain their original names and refer to whichever reference disk was supplied. The transport applies the proposed additions, replacements, renames and removals. Untouched files retain their timestamps. The verifier reports the actual changes from the reference and any differences from the expected inventory and volume label. Run application smoke tests on separate copies through the affected launch path. Use the saved AmigaOS 3.2.2.1 A1200 profile for the install and cold boot, and the Blizzard 1230 IV profile for relevant accelerator checks.
