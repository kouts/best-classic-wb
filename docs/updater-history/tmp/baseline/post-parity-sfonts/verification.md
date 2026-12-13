# Font viewer trials

The test used a disposable copy of the development installation from commit `0809d0b`. WinUAE reported a 68030, 68030 MMU, Blizzard 1230 IV, and 64 MiB board memory. The guest ran AmigaOS 3.2.2.1 with the optional CPU libraries on the test copy. [Profile log](profile.log)

## SFonts 1.3

The Aminet archive has SHA-256 `d0c799dc61b945901b7c6d4ea23e8ec6397105bc2d3920dcaa598ea8906736ef`. The shipped Tool icon opened the original executable in Workbench. Workbench ARexx returned 0 for each action and the native Version command reported SFonts 1.3. [Aminet](https://aminet.net/package/text/show/SFonts) [Launch log](result/open.log) [Version](result/version.log) [Preview list](sfonts-open.png)

The initial list displayed 129 entries from disk, ROM and RAM. SFonts reported the size 38 CGTimes preview as a proportional vector font and rendered custom sample text. It reported the size 15 Courier ISO-8859-9 preview as a fixed-width bitmap and rendered a second sample. [CGTimes details](cgtimes-info.png) [CGTimes sample](cgtimes-sample.png) [Courier details](courier-info.png) [Courier sample](courier-sample.png)

The alternate drawer contained one original Courier bitmap family at five sizes. SFonts displayed all five. Native `Assign LIST` returned `OS3.2:Fonts` before launch, `Reference:BitmapFixture` while SFonts browsed that drawer, and `OS3.2:Fonts` again after Escape exited SFonts. A background probe recorded the assignment while the SFonts process was active. [Alternate drawer](other-drawer.png) [Before](result/fonts-before.log) [During](result/fonts-during.log) [After](result/fonts-after.log)

The author calls SFonts freeware in its manual. Explicit terms for bundling SFonts in BCWB were not found in the archive.

## ViewFonts 2.02

The Aminet archive has SHA-256 `c4181cd343e22f896f8e3098ca541c4478592a2c4d1bfbf9422348fc70b6c15b`. The shipped Tool icon opened the original 19 November 1998 executable. The native Version command reported ViewFonts 2.02 and the existing ReqTools 38.1436. The test installed the executable, icon and help together on the disposable disk without replacing ReqTools. The original guide allows redistribution of the complete unchanged archive and states that registration is optional. [Aminet](https://aminet.net/package/text/font/viewfont) [Original guide](../post-parity-fontview-install/candidates/viewfont-original/Viewfonts2/viewfonts2.guide) [Launch log](result/viewfonts-open.log) [Version](result/viewfonts-version.log)

ViewFonts rendered the Compugraphic CGTimes font at size 30 on launch. Selecting Courier displayed its five bitmap sizes and rendered a preview at size 11. Changing Source to the same alternate drawer filtered the list to Courier, while the background native probe still returned `FONTS: OS3.2:Fonts`. TrueType requires the optional `ttf.library` and was outside this trial. Copy and delete were not exercised. The BCWB installer and reference hardfile were not changed. [CGTimes](viewfonts-open.png) [Courier](viewfonts-bitmap.png) [Alternate drawer](viewfonts-other-drawer.png) [Assignment before](result/viewfonts-before.log) [Assignment during](result/viewfonts-during.log)
