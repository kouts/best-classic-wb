# Workbench icons, shortcuts and settings verification

The changes address paths and shortcut behavior found during the paired stock and migration checks. Runtime trials used separate disposable copies of the fresh development hardfile in WinUAE 4.10.1 with the usual A1200 AGA 68020/68882, Kickstart 47.111 and AmigaOS 3.2.2.1 profile. Fixture media was read-only and socket emulation was disabled.

## XAD guide

Double-clicking the installed XAD project icon opened the guide's main index in MultiView. The icon now points to `SYS:Utilities/MultiView`. [Opened guide](runtime/xad/xad-guide.png) [Viewer task](runtime/xad/xad-guide-tasks.txt) [Stock requester](../archiving/rebuilt/stock-xad-guide.png)

## EjectADF

Two read-only guest-mounted ADFs started in `DA0:` and `DA1:`. The Tools menu ejected the selected `DA1:` image. Right Amiga+period left the `DA0:` image mounted. Right Amiga+J ejected the selected `DA0:` image. The English and German instructions use the new shortcut. [Menu entry](runtime/eject/eject-menu-item.png) [Menu result](runtime/eject/result/menu.log) [Original shortcut control](runtime/eject/result/period.log) [New shortcut result](runtime/eject/result/shortcut.log) [Stock checks](../card-and-removable-media/rebuilt/verification.md#ejectadf)

## FMSsys and Directory Opus

Workbench opened the shipped IconX project through WBLoad. In Directory Opus, right-clicking **Disk Arc** exposed the **FF0** action and launched the same project via DOpusRT. The adjacent **ADF->HD** button has an UnADF primary action and an empty alternate slot. Both FMS trials started without an `FMS:` assign or a mounted `FF0:`. The script assigned the installed FMSsys drawer, mounted the shipped `Empty` volume, and reached the native format confirmation. Ctrl+C cancelled formatting on both trials. The closed trial disks retain the shipped `Unit0` contents and metadata. [Workbench launcher](runtime/fmsicon/fms-launcher.png) [Directory Opus FF0 button](runtime/fmsdopus-verified/dopus-ff0-button.png) [Directory Opus launcher](runtime/fmsdopus-verified/fms-launcher.png) [Workbench mount log](runtime/fmsicon/result/fms-after.log) [Directory Opus mount log](runtime/fmsdopus-verified/result/fms-after.log) [Cancelled format](runtime/fmsdopus-verified/fms-mount-cancelled.png) [Button configuration](dopus-ff0-slots.json) [Stock evidence](../disk-devices/rebuilt/verification.md#fms-launcher-and-imaging)

## TinyMeter

The 2,540-byte profile points to `SYS:Expansion/NewMeter/Patterns/Leather`. The normal boot leaves TinyMeter dormant. Activating the shipped files on a disposable disk started TinyMeter from WBStartup using the shipped SNAP mode. The memory gauge updated as a RAM fixture was copied and removed. A second disposable trial changed the mode field to FILE to exercise the stored path and displayed the Leather pattern. The shipped profile retains SNAP mode. [Normal boot](runtime/tiny/tiny-dormant.png) [Optional activation and allocation](runtime/tiny/tiny-filled.png) [After removal](runtime/tiny/tiny-cleared.png) [Leather file mode](runtime/tinyfile-verified/tiny-updating.png) [Stock checks](../newmeter/rebuilt/verification.md#optional-tinymeter-431-on-separate-copies)

## Fresh development installation

The local development ZIP installed from a fresh AmigaOS 3.2.2.1 hardfile. Workbench booted with the installer media detached. The closed inventory matched all 8,689 expected entries. The six intended file replacements account for the full ZIP and hardfile delta. Amiga protection flags and comments match the previous install. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime checks](install-verification.json) [Local commits](commits.json)
