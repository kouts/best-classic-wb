# BestClassicWB updater history

The original updater transfer included planning notes, migration records,
source research and runtime evidence. A copy of the `tmp/` snapshot is kept
locally at `~/amiga-data/bcwb/updater-history/tmp/` on this machine.

The snapshot is also available in Git commit `8125bb3` under
`docs/updater-history/tmp/`. To restore a copy without changing the checkout,
run the following from the repository root.

```sh
mkdir -p /path/to/restore
git archive 8125bb3 docs/updater-history/tmp | tar -xf - -C /path/to/restore
```

The snapshot contains notes and reports. Some historical links refer to
hardfiles, archives, images and logs that must be preserved separately.
For current setup and commands, use the [package runbook](../../packages/README.md).
