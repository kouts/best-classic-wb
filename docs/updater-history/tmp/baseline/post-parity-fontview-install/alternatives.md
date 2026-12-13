# Free alternatives to FontView

The FontView 3.1 installer draft was shelved before commit. The development ZIP built and passed its contents comparison. The fresh WinUAE installer check was interrupted before installation, and no integration was committed. The archived draft is in [fontview-installer.patch](fontview-installer.patch).

## Recommended dedicated viewer

Uwe Schilling's ShowFont 1.1 launches from Workbench on AmigaOS 2.04 or later. It previews monochrome and colour bitmap fonts and Compugraphic outlines. It reads fonts from other drawers and supports sample text or a complete glyph set. The author permits redistribution with the six original files unchanged and requires written permission for commercial use. For a BCWB package, preserve the original icon, English and German manuals, and their icons together with the executable. The archived release is pinned at SHA-256 `4d2ace84d7d7db79199c6adf0f377da7d6fda45af1430ca24c2b02cdd35bbaef`. Its target-specific Workbench launch and font preview still need WinUAE testing. [Aminet readme](https://se.aminet.net/text/font/ShowFont_1.1.readme) [Original manual and terms](candidates/ShowFont_1.1-original/ShowFont/ShowFont.doc)

## Other options

- Font Explorer 1.1b is marked freeware on Aminet. Its Workbench build embeds CanDo, previews bitmap and colour bitmap fonts, and can install fonts. The author warns that changing directories changes the global `FONTS:` assignment and can disrupt other applications. The supplied archive and readme do not give explicit bundling terms. [Author's page](https://lifeschool22.itch.io/fontexplorer-amiga) [Aminet readme](https://se.aminet.net/util/misc/FontExplorer.readme)
- ViewFonts 2.02 is free with no registration required. Its terms permit distributing the unchanged archive. It previews bitmap and Compugraphic fonts and adds copy and delete commands. TrueType requires a separate library. [Original guide](candidates/viewfont-original/Viewfonts2/viewfonts2.guide)
- BCWB already ships CharMap 2.0b in `SYS:Tools`. Its GPL-licensed viewer covers glyph previews through the system font requester. The earlier WinUAE check verified its Workbench launch. [BCWB CharMap manifest](../../../packages/charmap.json) [WinUAE evidence](../post-migration-charmap-commodities-install/verification.md#charmap)
