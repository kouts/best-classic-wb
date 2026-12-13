# Batch 35 callers and ownership

| Entry point | Installed route |
| --- | --- |
| PowerPacker | The disk file identifies as pplib 37.8 020+ dated 23 July 2001. The Exec library base reports 37.7. The first-hunk init data contains 37 and 7. The publisher readme describes the 68020 requirement and reqtools requester dependency. |
| PPLoadSeg020 | The file identifies as 39.1, dated 19 July 1997. It opens powerpacker.library and installs a DOS patch. The SetFunction branch uses offsets −150 and −768 for LoadSeg and NewLoadSeg, with a DOS version check for the second. The installer, installed startup sequence, user-startup, failsafe and WBStartup entries contain no PPLoadSeg invocation. The older publisher manual recommends explicit startup installation. The installed command has execute disabled. |
| XPK master | The 5.2 master opens compressors/xpk%.4s.library for the selected method. The shipped English guide is version 1.70. Stock has no dedicated help, drawer or command icons for this batch. The upstream xPack, xPK and prefs tools are absent from the stock installation. |
| LHLB | The installed xpkLHLB.library 1.0 opens lh.library. Its wrappers use library vectors −30, −36, −42 and −48, matching the authors' FD for CreateBuffer, DeleteBuffer, LhEncode and LhDecode. Batch 34 owns lh.library and its English manual. |
| PWPK | The installed xpkPWPK.library 0.92 bears a '030 version marker and references powerpacker.library. Its native stream has an XPKF header. |
| XFD foreign data | The XPK guide describes the default-off fallback and names PowerPacker and ProPack. The matching source routes supported types through the XFD recognition and decrunch ABI. Batch 29 owns the XFD master, commands, external depackers and xfd help drawer. The tested PP20 recognizer is built into the master as PowerPacker Data. |
| Applications | ABackup, SuperDuper, EaglePlayer and DeliTracker have optional XPK consumers. Their files retain their catalogue owners. |

[Publisher startup manual](https://aminet.net/package/util/pack/PPLoadSeg) [PowerPacker 020+ release](https://se.aminet.net/util/libs/pplib020.lha) [XPK developer FD](https://aminet.net/package/util/pack/xpk_Develop) [XPK source archive](https://se.aminet.net/util/pack/xpk_Source.lha) [Batch 34 callers](../archive-and-compression-helpers/caller-trace.md) [PPLoadSeg disassembly](research/pploadseg-disassembly.txt) [LHLB disassembly](research/lhlb-disassembly.txt)

XPK owns Libs/compressors and each installed plug-in. CRM2 and CRMS match the author's Crunch-Mania 1.91t archive. Batch 36 retains the queued Libs/CrM.library and the English CrM guide. The existing payload and system own C, Libs, the English help drawer and the startup paths. [Metadata and archive comparison](archive-comparison.json)

| Plug-in | Installed identification | Exact source |
| --- | --- | --- |
| BLZW | 3.0 | BetterWB Bonus |
| CBR0 | 1.0 | XPK User |
| CRM2 | 1.1 | Crunch-Mania 1.91t |
| CRMS | 1.1 | Crunch-Mania 1.91t |
| DLTA | 0.1 | XPK User |
| DUKE | 1.6 | XPK User |
| ENCO | Version 1.0, Encoder 0.1 | BetterWB Bonus |
| FAST | 1.10 | XPK User |
| FEAL | 1.03 | BetterWB Bonus |
| FRLE | 1.0 | XPK User |
| HFMN | 1.36, 68000+ | XPK User |
| HUFF | 0.64 | XPK User |
| IDEA | Library 0.99, method text 1.0 | BetterWB Bonus |
| IMPL | 1.0.79 | XPK User |
| LHLB | 1.0 | BetterWB Bonus |
| MASH | 1.98, 000 | XPK User |
| NONE | 1.4 | XPK User |
| NUKE | 1.7 | XPK User |
| PWPK | 0.92, 030 marker | BetterWB Bonus |
| RAKE | 1.7, 68000 | XPK User |
| RDCN | 3.1 | BetterWB Bonus |
| RLEN | 1.3 | XPK User |
| SHRI | 2.2 | XPK User |
| SMPL | 1.0 | XPK User |
| SQSH | 1.10, base 68000 build | XPK User |
