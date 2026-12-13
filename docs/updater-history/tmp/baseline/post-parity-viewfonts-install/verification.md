# ViewFonts 2.02 installer verification

Local commit `fb2a29a` installs the original ViewFonts executable as `SYS:System/FontView`, which is the tool name used by the existing BCWB icon. Online help is at `SYS:System/Viewfonts2.guide`. The complete upstream archive is at `SYS:Storage/viewfont.lha`. The shared ReqTools library came from the existing BCWB package. [Aminet](https://aminet.net/package/text/font/viewfont)

## Fresh WinUAE install

The WinUAE installer ran on a verified copy of vanilla AmigaOS 3.2.2.1. The installed disk cold-booted with both test volumes detached. It matched 8,701 expected entries by path, type, content, protection and comment. Relative to the previous development install, the disk contained exactly the three added files. The 3,190-byte `FontView.info` retained SHA-256 `e0244c207a664435ed42dd544154522c6fc78d5ee303592ba9c7e2166de99c9e` and its protection and comment. The archive, executable and guide matched their pinned hashes. The native UnZip wrapper returned its usual status 1. The filesystem comparison found all expected files. [Installer completion](installer-complete.png) [Cold boot](rebooted-workbench.png) [Inventory comparison](verification.json)

## Workbench launch and functions

A byte-verified copy of the fresh disk ran on the A1200 profile with a Blizzard 1230 IV, a 68030 MMU, 64 MiB of accelerator memory and the optional CPU libraries. Workbench selected `SYS:System/FontView` and invoked its normal Icons → Open action. All four ARexx operations returned 0. The installed tool reported ViewFonts 2.02 and used ReqTools 38.1436. [Profile](viewfonts-profile.log) [Workbench route](launch-result/open.log) [Native versions](launch-result/version.log)

CGTimes at size 30 and bitmap Courier at size 11 both rendered. Browsing the read-only Courier fixture showed all five sizes, while `Assign LIST` still showed `FONTS:` pointing to `OS3.2:Fonts`. The Help key opened the installed AmigaGuide. [CGTimes](viewfonts-cgtimes.png) [Courier](viewfonts-bitmap.png) [Alternate drawer](viewfonts-other-drawer.png) [Assignment check](launch-result/fonts-during.log) [Online help](viewfonts-help.png)
