# Batch 53 printing ownership and sources

The pre-batch coverage report and direct read-only scans of the vanilla AmigaOS 3.2.2.1 and stock BestClassicWB 2.1.12 hardfiles agree on 138 uncovered files and one drawer. The stock image SHA-256 is a93795e88972599ef663f61e89b649ddd8605dd95a53ea3710331abb7e5e2957. The per-path map records both images' literal path spellings, hashes, sizes, protection masks, comments, available embedded versions and printer segment version words. Old drivers sometimes carry different segment and marketing versions. For example, CanonBJ130 has segment version 35.8 and a $VER string of 8.2. [Read-only ownership audit](stock-ownership.json) [Coverage before Batch 53](package-coverage-before.json)

| Stock change | Count | Owner |
|---|---:|---|
| Additional driver binaries in Devs/Printers | 58 | Additional printer drivers |
| New icons for the 58 additional binaries | 58 | BCWB printing icons |
| Replacement icons for existing Devs/Printers drivers | 15 | BCWB printing icons |
| Replacement icons for the Devs and Storage Printers drawers, Printer, PrinterGfx, PrinterPS, InitPrinter and PrintFiles | 7 | BCWB printing icons |
| Shared Devs/Printers drawer metadata | 1 drawer | Additional printer drivers |
| Total expected | 138 files, 1 drawer | |

All mapped files have mask 2 and an empty comment. Devs/Printers changes from vanilla mask 60928 (0xee00) to stock 0 and retains an empty comment. The 14 AmigaOS driver binaries have mask 52226 (0xcc02) and stay sourced from the clean OS. Printer 47.13, PrinterGfx 47.8, PrinterPS 47.10 and InitPrinter 45.1 retain mask 60960 (0xee20). PrintFiles 45.2 retains 60928 (0xee00). Their binaries, the storage drivers and drawer, printer.device, its port devices and the Port-Handler are OS inputs. The shared Devs, Storage, Prefs, Tools and ENV/ENVARC hierarchy retain their existing ownership. The general-purpose CMD and its icon are recorded for context. The executable is an OS input and its BCWB replacement icon remains with shared assets. Neither image contains a persistent printer, graphics or PostScript print profile. The legacy Devs/system-configuration has identical bytes, mask and comment on both hardfiles and remains OS-sourced. NewMeter's print pictogram and DOpus print module/catalogues retain their existing package owners.

## Exact sources

Six Aminet archives directly supply the installed 68000 variants. 

| Installed driver | Stock embedded version | Pinned archive |
|---|---|---|
| Epson_Stylus_400.000 | 40.24 | Epson_400.lha |
| Epson_Stylus_600.000 | 40.25 | Epson_600.lha |
| Epson_Stylus_Color.000 | 40.28 | EpsonColor_v40.lha |
| HP_Deskjet_400c.000 | 40.17 | HP_Deskjet400C.lha |
| HP_Deskjet_600C.000 | 40.17 | HP_Deskjet600C.lha |
| HP_Deskjet_900C.000 | 40.14 | HP_Deskjet900C.lha |

The existing BetterWB3.zip pin supplies all other driver paths, including the stock-cased `Okimate_20.2` from `okimate_20.2` and `HP_Laserjet_D.000` from `Laserjet_D.000`. Its SHA-256 f6ba4e57cee471d85240cb3213bb171cd3bcd41ce7ce7f18efa43a647302df01 matches the original inner ZIP extracted read-only from `BONUS31_#3.adf` in Gulliver's publisher bundle. All 58 driver paths match that inner ZIP by bytes and are independently corroborated by the local extracted BestWB tree. The stock names of duplicate streams are still mapped to their corresponding original members. The stock installer copies the BCWB payload to the system disk. The different BetterWB Storage path is evidence of provenance. [BetterWB publisher bundle](https://lilliput.amiga-projects.net/Files/BetterWB.zip) [Publisher Bonus ADF comparison](publisher-bonus-comparison.json) [Exact candidate members](exact-candidates.json) [Aminet directory](https://se.aminet.net/driver/print/)

The older standalone releases behind the Bonus bundle remain archival leads. The current Aminet Olivetti JP and JP790 68000 members are 7,316 and 7,184 bytes, while stock has 7,332 and 7,196. Gemini10X has a 5,452-byte driver, while stock Gemini.10X has 4,416 bytes. Laserjet_D_Src contains sources for comparison rather than a ready binary. The checked candidate list records an alternate Epson Stylus II URL miss and three LZH failures separately from decoded comparisons. The serialized BCWB icons all use checked repository inputs. No exact external icon input was selected. [Archive fetch and extraction results](candidates/fetch-results.json)
