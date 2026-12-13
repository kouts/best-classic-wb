# BenchTrash 1.80 WinUAE pilot

**Result:** Passed the staged 1.80 candidate pilot against the 2.1.12 stock reference. The stage-2 proposal and production pins were left unchanged.

## Setup and artifacts

- WinUAE **4.10.1 (2023.01.23) 64-bit**, executable `pilot/validation/winuae/winuae64.exe`; A1200 profile, Kickstart **47.111**, **68020/68882**, 2 MiB Chip RAM, 128 MiB Z3 RAM. Socket emulation and CD automapping were off; the guest stayed offline.
- Profiles: `pilot/validation/install.uae`, `reboot.uae`, `stock-smoke.uae`, and `candidate-smoke.uae`. The candidate transport was mounted read-only as `BENCHCAND:` during installation. Both smoke profiles mounted the Batch 42 fixture share read-only as `Reference:`.
- Fresh CLI build: `pilot/validation/candidate-rebuild-check.hdf`; prepared transport: `pilot/validation/candidate.hdf`. Their container hashes differ, but the seven guest entries match by path, type, size, content hash, protection and comment. See [transport input verification](validation/evidence/transport-input-verification.json).
- The writable install disk was seeded from `BCWB-v2.1.12-installed.hdf`; its initial hash matched the reference. The closed install disk is `pilot/validation/installed.hdf`. Whole-install verification is [here](validation/evidence/installed-verification.json).

## Results

- The installer displayed **Package installation complete**. After detaching the transport, a new WinUAE process cold-booted the candidate to Workbench. The closed image matched the complete proposal: OS3.2 volume, **8,689 entries**, no additions/removals, and exactly two changed files. [Actual installed diff](validation/evidence/installed-actual-diff.json)
- Paired smoke copies were run from the closed stock reference and verified candidate. The stock startup icon opened **BenchTrash 1.76** settings; the candidate icon opened **BenchTrash 1.80** settings. Each showed Delete All Files selected, with Progress Bar and Confirmation Requester enabled. The screenshots and routes are in `pilot/validation/` (`stock-settings.png`, `candidate-settings.png`).
- On both copies the confirmed one-file drop removed only the fixture's `DropMe` and `DropMe.info`; `KeepMe` and `Desk.info` retained their fixture SHA-256. The stock guide reported BenchTrash 1.75 / Guide 1.36; the candidate guide reported BenchTrash 1.80 / Guide 1.37. See [paired smoke verification](validation/evidence/paired-smoke-verification.json) and the `stock-drop-confirm-2.png`, `candidate-drop-confirm.png`, `stock-guide.png`, and `candidate-guide.png` captures.
- `WBStartup/BenchTrash.info` is byte-identical to stock (SHA-256 `f158755c…f1faa3f5`), including its parsed tooltypes, protection and comment. Its Amiga timestamp remains `16.11.2026 22:48:55.40`. See [startup icon preservation](validation/evidence/startup-icon-preservation.json).
- The exact stock reference hash remains **`a93795e88972599ef663f61e89b649ddd8605dd95a53ea3710331abb7e5e2957`**. The staged proposal hash remains **`5360c64a633aeefc2e175225f404f1d31f2e6e8f15761a3f95c701caf08e572a`**. WinUAE was closed after the candidate smoke.

## Limits

This run covers the saved 68020/68882 A1200 profile only; it does not establish 68030 accelerator or performance behavior. It exercises startup icon launch, default settings display, one confirmed file deletion, fixture control preservation, and the English guide. Settings persistence, alternate trash modes, bulk deletion, hardware ejection and network behavior were not exercised. Modification timestamps are excluded from whole-install parity; the BCWB startup icon timestamp was separately checked.
