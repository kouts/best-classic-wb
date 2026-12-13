# SnoopDos 3.11 research notes

## Source and archive

- Exact OS3.x package: `util/moni/SnoopDos.lha`, upstream Aminet URL: https://aminet.net/util/moni/SnoopDos.lha
- Archive SHA-256: `0fb51361fe82b125971b190b78a81cb43c0a631c9d075a37b0110a0617612aba` (137,323 bytes).
- Primary source evidence: Aminet mirror index lists `SnoopDos.lha` dated 2021-08-16 at 134K: https://www.ftp.rrze.uni-erlangen.de/aminet/util/moni/ . Aminet records this package as SnoopDos, author Eddy Carroll, uploader Thomas Richter, type util/moni, version 3.11, architecture m68k-amigaos >= 2.0.4. It states the executable is rebuilt for plain 68000. The author’s archive notes included in LhA identify the update history through 3.11.
- Secondary corroboration: the 2021 release announcement identifies the OS3.x Aminet archive and explains the 3.11 correction: https://www.ppa.pl/aktualnosci/snoopdos-3-11.html .
- Confidence: high for package identity/version and exact Aminet archive path. SHA-256 independently calculated from downloaded archive. No separate upstream checksum was found.

## Archive comparison

The archive has 9 files. Five files are byte-identical to the shipped BCWB files and the installed reference:

| Archive member | BCWB payload / installed destination | Result |
| --- | --- | --- |
| `snoopdos` (96,108 B) | `Tools/snoopdos` | exact, SHA-256 `e42cb2a64d6e0bdac9ede616d4c0f9e9f6f9b92a545c81675af5b73b748ac5a2` |
| `Readme.first` (2,896 B) | `Locale/Help/english/SnoopDos/Readme.first` | exact, SHA-256 `d4106c125299abe4eb760b54627dfdd2392be9a0ca2a3e0a6b175c076aefe167` |
| `Readme_latest` (7,604 B) | `Locale/Help/english/SnoopDos/Readme_3.10` | exact, SHA-256 `5853d34264cc18890c7aff5759d93ed37ba385ae724b385cd352e2cd553b9a7a` |
| `SnoopDos.guide` (243,908 B) | `Locale/Help/english/SnoopDos/SnoopDos.guide` | exact, SHA-256 `dda0b1a038164f2dcc4633f6496251ffa8ea9ee95890cee08ce8490bc5ba474e` |
| `SnoopDos.readme` (8,175 B) | `Locale/Help/english/SnoopDos/SnoopDos.readme` | exact, SHA-256 `e9bb1442a1c214cd115e1efcbbe5c3fb83e7c2f2cbc76e30f9ebc8cdc5d3f474` |

The archive’s `SnoopDos.info` (675 B; SHA-256 `ba967d4ef991e735ade3f71d58e96ac000de36caf5221cf420bbea3c6b4072fa`) is not byte-identical to the shipped `Tools/SnoopDos.info` (1,392 B; SHA-256 `bb928146951598c3501f9760c6ebe006e3233d31275cd1b4bf681cecd16069b0`). Treat the shipped icon as a BCWB replacement pending visual/icon metadata review. Three archive sidecar icons—`Readme.first.info` (835 B), `Readme_latest.info` (835 B), `SnoopDos.guide.info` (840 B)—are not shipped. Thus 5/9 members are exact matches, 1/9 is represented by a differing replacement icon, and 3/9 are omitted sidecar icons.

## Installed reference

Installed inventory paths show `Tools/snoopdos` (96,108 B, protection 2), `Tools/SnoopDos.info` (1,392 B, protection 2), plus the four help files listed above (protections 2). The matching file hashes agree with payload and archive. No distinct launch script, prefs, or configuration file is attributed to SnoopDos by these inventories. A click-to-launch Workbench icon exists as the `Tools/SnoopDos.info` icon; archive also contains an icon of same name but it is replaced. The archive’s `SnoopDos.guide.info` icon is not installed.

## Suggested next migration step

Treat SnoopDos 3.11 as a verified package candidate with five upstream files and one BCWB-supplied/replacement icon; record the three omitted sidecar icons explicitly if the migration catalogue tracks archive omissions. Before adoption, inspect the two `SnoopDos.info` icons in an Amiga icon viewer or parse their icon metadata to document the BCWB replacement’s differences, then test package installation/Workbench launch and metadata preservation in the existing disposable workflow. No upstream adoption or tracked changes were made.
