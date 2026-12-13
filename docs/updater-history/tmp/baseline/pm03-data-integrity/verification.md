# PM-03 first six findings

Restarted the pass on disposable copies of stock and verified rebuilt 2.1.12 in WinUAE 4.10.1. The original full-track diagnostic exceeded the allotted run time. The restart ran the naming check on two cylinders, with independent byte comparisons for standard and extended reads. Four fixes passed targeted runtime checks and the combined local candidate install. Two findings need review. The verified 2.1.12 controls remain available for comparison. [Runtime verification](runtime-verification.json) [Candidate build recipe](build-candidates.py) [Closed install verification](combined-install-verification.json)

## UnADF raw FFS extraction

**Fixed and verified in a local candidate.** The shipped binary writes whole blocks and then calls `SetFileSize`. It produced exact output when writing directly to a native FFS drawer, while RAM output retained padding to 512-byte boundaries. The candidate seeks to the logical end before truncating. Both `RAM:` and native FFS yielded the exact original bytes, lengths, protection and comments for all eight files. The fixtures include 1, 82, 511, 512, 513, 1,024 and 1,025-byte inputs. The tested input was FFS. [RAM results](candidate/guest-output/unadf-ram.log) [Native results](candidate/guest-output/unadf-native.log) [Candidate proposal](candidates/unadf/update-diff.json)

## UnADF gzip input and status

**Open investigation.** SnoopDos recorded successful `OpenLib` calls requesting `xfdmaster.library` version 38 on both guests. The installed library is 39.15. UnADF rejected both valid gzip fixtures and an invalid file with return code 0. `xfdDecrunch` expanded the same valid gzip fixture to the exact 901,120-byte ADF. The diagnostic candidate enabled external recognition and identified GZip, then UnADF rejected the reported decompression size of 0 bytes before trying to unpack. Keep the two-step decode-to-ADF route available. The direct route needs a bounded way to obtain a valid output size and propagate load failures as a nonzero result. [Stock trace](stock-restart/guest-output/openlibrary.log) [Rebuilt trace](rebuilt/guest-output/openlibrary.log) [Decode control](rebuilt/guest-output/xfd.log) [Recognition trial](gzipcheck/guest-output/gzip-candidate.log) [XFD flag definitions](https://morphos-team.net/sdk/includes/libraries/xfdmaster.html)

## rawread output suffix

**Fixed and verified in a local candidate.** The original created `old.adf.adf`. The candidate created `bare.adf` and retained `present.adf`, `uppercase.ADF` and `extended.adf` exactly. Standard output matches the source for cylinders 0–1 by byte comparison. Extended output matches the original diagnostic for the same cylinders. All six commands returned 0. The installed Directory Opus actions still depend on the separate `DOpusRT` and execute-permission work in PM-04. [WinUAE run](rawread/guest-output/rawread.log) [Candidate proposal](candidates/rawread/update-diff.json)

## CopyIcon legacy ToolWindow

**Deferred with reason.** Batch 40 observed the legacy ToolWindow value in ProcessIcon's tooltype view before a write. That route reads the DiskObject through the icon library. This places the first observed substitution before CopyIcon's save. The current stock scan parsed 666 icons and found zero legacy ToolWindow values. The remaining three `.info` entries are the iGame PNG variants and the DiskObject parser rejected them. Ordinary tooltype preservation passed in Batch 40. The maintainer has not seen CopyIcon lose a tooltype in regular use. Defer the fixture finding until a real icon reproduces it. Then compare a direct icon.library load/save round trip with both inputs. [Batch 40 comparison](../icon-tools/rebuilt/verification.md) [Stock scan](copyicon-installed-scan.json)

## DMS archive year

**Fixed and verified in a local candidate.** DMS `VIEW` prepended `19` to the stored years-since-1900 value. The candidate formats the full year and displayed 1999 and 2026 on two archive fixtures. `TEST` passed CRC and track verification for both. The older fixture changes the original fixture's date and updates its header CRC. [Listing](candidate/guest-output/dms-candidate.log) [Archive tests](candidate/guest-output/dms-tested.log) [Candidate proposal](candidates/dms/update-diff.json)

## UnTAR epoch date

**Fixed and verified in a local candidate.** The plain and gzip-wrapped archives list 1970 and 1977 as those years, with matching 1978, 1999, 2000 and 2026 controls. The dates follow the guest's existing timezone handling. Extraction matched all six archived payloads. The fix is scoped to the listing. Pre-1978 extracted filesystem dates remain a compatibility question. [Listings](candidate/guest-output/untar-candidate.log) [Extraction](candidate/guest-output/untar-candidate-extract.log) [Candidate proposal](candidates/untar/update-diff.json)

## Combined install and handoff

The local read-only HDF installed the four binaries through the package `COPY CLONE` path. The first run closed after the install marker and retained a stale size for the last file. The repeat checked the installed length in the guest and allowed the filesystem to flush before closing. A cold boot with the transport detached matched the expected inventory across all 8,689 entries and the `OS3.2` volume. The expected delta in this test is four content replacements. The guest protection and comments match stock. The runtime command tests used execute-enabled RAM copies. [Transport](PM03-candidates.hdf) [Guest file length](installed-repeat/result/last-installed.txt) [Full inventory comparison](combined-install-verification.json)

The local manifests and build recipe are ready for a development assembly once its pinned baseline has passed. Continue the PM-03 queue with ARJ dates, the exploratory Zip stall and HackProPack result codes, then the PM-04 launcher work. [Remediation plan](../../docs/post-migration-remediation-plan.md#pm-03-data-integrity-and-command-results)
