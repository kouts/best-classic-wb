# Batch 50 XHelvetica source research

The research pass is complete. The manifest pins the exact 11-pixel strike from Martin Huttenloher’s MagicWB 1.2p public archive at FUNET. MagicWB 2.1p continues to supply the 9- and 13-pixel strikes. The 784-byte stock descriptor remains a SHA-256-checked BCWB file while its independent archive provenance stays open. The package retains its four files, its drawer, file protection mask 2, drawer mask 0 and empty Amiga comments. [WinUAE verification](rebuilt/verification.md)

## Stock inventory

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `Fonts/XHelvetica.font` | 784 | `e2942605f4edc8a88a0e74d344720af2b4ee43dd82861ed7470e9c3d09574719` |
| `Fonts/XHelvetica/9` | 4,404 | `a48082efa54cc6f540048c6c3c6392883ca23b2c78d10747932a4a9e0787d32a` |
| `Fonts/XHelvetica/11` | 5,104 | `6153375487a336d53babf03fe7b9c193ec93e26b77421c667f82daef23e96f1d` |
| `Fonts/XHelvetica/13` | 5,780 | `44bf610ab7dac7d29dc5f93b7c10c0270680712872793b78fbb67df0bd132c65` |

The checkout inputs, published stock ZIP and read-only installed stock HDF agree on all four streams. The descriptor starts with `0f000003` and has three 260-byte records in order **9, 13, 11**. The strike HUNKs have no embedded `$VER:` string. Candidate release names come from the containing distribution. The member comparison records exact byte equality, lengths, all SHA-256 values, archive or filesystem paths and metadata, and raw record hashes and order. [Comparisons](member-comparison.json) [Stock inventory](../installed-additions.json) [Closed HDF manifest verification](rebuilt/manifest-verification.log)

## Period archive and alternate strike sources

The FUNET index dates `MagicWB-1.2.lha` to 18 December 1993. The adjacent readme identifies the author as both author and uploader and describes version 1.2p as freely distributable. The payload paths identify MagicWB 1.2p. The freshly retrieved LhA is 467,392 bytes with SHA-256 `9b725f8803eb3efa17b3fe57bb18e5960cf5cf203d8e8f3a15527fb33dfc3b1e` and matches both the earlier checkout research copy and Apaja’s `MAGWB12P.LHA` byte for byte. Apaja attributes its copy to MBCD and records an 11 October 1995 MBnet listing. [FUNET index](https://ftp.funet.fi/pub/amiga/utilities/workbench/) [Author readme](https://ftp.funet.fi/pub/amiga/utilities/workbench/MagicWB-1.2.readme) [Pinned LhA](https://ftp.funet.fi/pub/amiga/utilities/workbench/MagicWB-1.2.lha) [Apaja entry](https://www.apajalista.net/id?id=65919)

The July 1994 GTI–Schatztruhe Aminet CD 3 is a period distribution carrying the same complete LhA at `Aminet/util/wb/MagicWB12p.lha`. The preserved ISO is 612,675,584 bytes and matches the TOSEC SHA-1 `7fd37df6bf71f324c9e750e8bb2f6a6ad6c85ba9`. The CD index and July 1994 magazine reference use the Aminet filename. Extraction from the hash-matched ISO confirms the bytes. Apaja and the CD corroborate the distribution of the same author archive. [CD preservation entry](https://data.spludlow.co.uk/tosec/tosec-iso/Commodore%20Amiga%20-%20CD%20-%20Compilations%20-%20%5BISO%5D/Aminet%203%20(1994)(GTI%20-%20Schatztruhe)%5B!%5D%5BJul%201994%5D%5BI-6179%5D) [Period CD index](https://www.amigafuture.de/app.php/kb/viewarticle?a=3006) [ISO and LhA verification](aminet-cd3-verification.json)

The pinned member `MagicWB1.2p/Fonts/XHelvetica/11` is verbatim stock, as is the 1.2p 9-pixel strike. The 1.2p 13-pixel strike is 5,780 bytes with SHA-256 `a7aaa0ba13731ab271316b3ab504b55a6c00f4ee2d93f2fbb24e25613c23f0ed`. MagicWB 2.1p’s 13-pixel strike is the exact match. The 5,104-byte 2.1p 11-pixel strike has SHA-256 `bf935dd97368c59e52b953024a8e5ff2e9f4fcf4e75a72ff0eddb199121c89b5` and differs from stock at 1,537 byte offsets, including 1,344 glyph bitmap bytes. ClassicWB OS39 v28 and its HstWB conversion match all three strikes. ClassicWB FULL, ADVSP and LITE v28 and the HstWB FULL conversion match only the 9- and 13-pixel strikes and carry the 2.1p 11-pixel stream. [ClassicWB OS39 publisher archive](https://download.abime.net/classicwb/ClassicWB_OS39_v28.zip) [HstWB OS39 distribution](https://github.com/henrikstengaard/classicwb-os39-package/releases/tag/28.2.1) [Member measurements](member-comparison.json) [Batch 18 byte offsets](../fonts-and-font-library/archive-comparison.json)

## Exact descriptor search

| Source checked | Descriptor results |
| --- | --- |
| MagicWB 1.2p on FUNET, Apaja and Aminet CD 3. MagicWB 2.1p on Aminet and mirrored copies previously checked in Batch 49 | 784 bytes, order 11, 9, 13, SHA-256 `6d48703c6eb4a5d840bf7d9806caac059cd1353f0238e839c08b1c26937f3ef1`. All three raw records match stock. |
| Bloodwych ClassicWB v28 OS39, FULL, ADVSP and LITE and HstWB OS39 and FULL conversions | 784 bytes, order 11, 13, 9, SHA-256 `66eff0df03725cf4e60c88d54235b21c5fbccdb666cb87b8f755bbaf09c22db9`. All three raw records match stock. |
| Preserved MagicWB v1.0 two-disk set, and early ALE and Alfred LhA reissues checked in Batch 49 | 524 bytes, two records in order 11, 9, SHA-256 `32e216b4cc57efe0b6a9be919573b8d0d31562bf9ebeb011d150b2d52b529b34` on disk 1. The two differently sized strikes on disk 1 also differ. Disk 2 has zero target members. |
| Registered MagicWB 2.0, 2.0e demo, and Alfred DMS | No XHelvetica members in the checked registered self-extractor payload or 2.0e demo. The newly decoded Alfred DMS carries `MagicWB20.run`. The LhA payload yielded zero target members. |
| AIAB r10.7 Beta 9, AmigaSYS 4 AGA and its R1.3 update | No target members in the checked distributions. |
| Local working OS3.9 ClassicWB and OS3.1.4 ClassicWB HDFs, a 3.2.2.1 BCWB hardfile and the two extracted system backups | All four stock streams including the descriptor match. The working copies and backups have unverified release lineage. The sampled local `ClassicWB_2016.hdf` and extracted BestWB tree have zero target members. |

Reordering the measured 1.2p/2.1p records by zero-based indices `[1, 2, 0]` or ClassicWB’s by `[2, 1, 0]` reproduces the stock digest. Those permutations are diagnostic. A verified archive supplying the verbatim descriptor with order **9, 13, 11** is still open. [Raw records and hashes](member-comparison.json) [Prior searches and local paths](../research-magicwb-fonts/evidence.md)

The current Aminet, Swedish Aminet and FAU routes for `util/wb/MagicWB12p.lha` returned 404. Exact Wayback CDX queries for the canonical Aminet and WUSTL FTP URLs returned empty arrays. Prior SASG captures show the 2.0e demo and subsequently the 2.1p download. SASG’s October 1997 announcement describes updated fonts in 2.1p. The November 1994 Aminet CD 4 index names `biz/demo/MagicWB20d.lha` at 263K. Batch 49’s two direct 2.0d routes returned 404. Remaining leads are the CD 4 copy itself and a verifiably preserved registered MagicWB 1.5 release. The 1.2p readme announces 1.5 with nine bundled fonts. Its descriptor order is unmeasured. [SASG release announcement](https://www.cucug.org/amiga/aminews/1997/971001-sasg) [Aminet CD 4 index](https://se.aminet.net/docs/lists/Aminet-CD-04.lha) [Primary requests](primary-requests.json) [Follow-up requests](followup-requests.json) [CD 3 download resume](aminet-cd3-resume.log)

Next ready is Batch 51, Zip 2.2 Amiga without encryption source research. [Migration queue](../../docs/migration-queue.md)
