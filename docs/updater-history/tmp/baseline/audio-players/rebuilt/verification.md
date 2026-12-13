# Audio player batch verification

DeliTracker 2.34 and EaglePlayer 2.06 landed in local commit `a822ae8` on `rearchitecture/v2.1.12-baseline`. Both manifests built verified transport hardfiles. Standalone checks compared each manifest with the stock hardfile and its transport. Across the pair, 378 files match pinned Aminet archive contents and 364 use the pinned BCWB checkout, including shipped configs and icons.

The full build verified all 3,459 shipped files against the published ZIP. It produced the same ZIP bytes as the previous verified rebuild, with SHA-256 `bcf6a44cb6daae3aaa56f6295334318f5fea6066d507c43bc4a420694be8e6d5`. The existing installer ran on a disposable AmigaOS 3.2.2.1 hardfile, and the guest rebooted to Workbench. Installed parity passed across all 8,689 entries, with 3,813 added or changed paths traced. [Install completion](install-complete.png) [Workbench](workbench.png) [Installed parity](installed-parity.json) [Source ledger](BestClassicWB.sources.json)

DeliTracker opened in WinUAE. EaglePlayer opened and showed a configuration warning for line 11, `LoadModule "OS3.2:Temp/"`. The stock hardfile produced the same warning when launched with the same Workbench command. Both smoke checks used disposable copies. Audio playback remains untested. [DeliTracker](delitracker-start.png) [Rebuilt EaglePlayer](eagleplayer-rebuilt-warning.png) [Stock EaglePlayer](eagleplayer-stock-warning.png)

The upstream check found identical bytes at all three pinned audio archive URLs. The per-package evidence records shared library matches for later batches. [Upstream check](../update-report.json) [DeliTracker sources](../delitracker-evidence.json) [EaglePlayer sources](../eagleplayer-evidence.json)
