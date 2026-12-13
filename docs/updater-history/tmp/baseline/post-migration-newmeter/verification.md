# NewMeter 1.466 adoption

Commit `78d0ce3` updates both Workbench executable copies from the pinned `NewMeter-1.466-20261103.lha` publisher archive. Both payloads are 48,468 bytes with SHA-256 `fcf73f6e0694e633917e0be18ccc7ff91f6dc0102c78f6db9db887b3d2650a00`. The previous icons, Workbench tooltypes, catalogs, and TinyMeter settings are preserved. [Source ledger](media/BCWB.sources.json)

The local ZIP was installed on the verified vanilla AmigaOS 3.2.2.1 hardfile with the existing offline A1200 profile in WinUAE 4.10.1. A boot with the installer media removed reached Workbench. All 8,698 filesystem entries matched the expected inventory by literal case, type, content, protection and comments. The only changes from the previous verified install were the bytes of the two NewMeter executables. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Install and runtime inventory](install-verification.json)

## WBStartup

The installed startup icon launched NewMeter automatically. The guest reported 1.466, the NewMeter and NewMeter Idle Task processes were present, and the meter rendered in its configured Workbench position. CPU read 0% at idle, 100% during the timed guest load and 0% after recovery. The load returned 0. [Version](runtime/startup/result/meter.log) [Idle](runtime/startup/idle.png) [Loaded](runtime/startup/loaded.png) [Recovered](runtime/startup/recovered.png)

## Expansion

A separate clone held back only the startup icon and had no NewMeter task before launch. The Workbench Icons Open action on the installed `Expansion/NewMeter/NewMeter` icon produced the 1.466 task and rendered the meter at its alternate position. The Expansion icon has IDLETASK disabled, and the meter displayed 60% in the idle capture. The closed clone differed from the fresh install only by the intentionally held startup icon. [Before launch](runtime/expansion/before-launch.png) [Workbench launch](runtime/expansion/result/launch.log) [Version](runtime/expansion/result/meter.log) [Expansion meter](runtime/expansion/idle.png)
