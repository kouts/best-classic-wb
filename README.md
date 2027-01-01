# BestClassicWB

BestClassicWB is an enhancement pack for the AmigaOS v3.2.2.1, which is based on the original [ClassicWB](https://classicwb.abime.net/) distribution.  
It provides a pre-configured Workbench environment, includes a large selection of pre-installed software and utilities, and is designed to be easy to use for beginners and advanced users alike.

![BestClassicWB](./best-classic-wb.png)

## Features

- Based on the original ClassicWB distribution
- GlowIcons included in the original ClassicWB, plus DefIcons icons
- Extra datatypes
- Extra libraries including PeterK icon.library
- Additional commodities/utilities in WBStartup
- FBlit, FText
- MUI, available on demand with `Execute S:Enable-MUI`
- AmiNetXDuo Minimal for on-demand IPv4 networking
- BCWBUpdate for online and offline Workbench updates
- EaglePlayer for MP2 and MP3 playback from Workbench
- Other useful programs such as DOpus, WHDLoad + GameRunWB, Delitracker, PPaint, WBDock
- More...

## Requirements

- An AGA Amiga (1200/4000) with an accelerator and some RAM, or a similar WinUAE setup.
- A clean install of AmigaOS 3.2.2.1

## Installation

Install on a clean AmigaOS 3.2.2.1 system. Back up your disk first: the installer changes system files and settings. Installing over an existing BestClassicWB installation is not supported.

### Install from the HDF in WinUAE

1. Download `BCWBInstall.hdf` from the [release](https://github.com/kouts/best-classic-wb/releases).
2. Add it as a **second hardfile** in WinUAE, with read-only enabled. If WinUAE asks for geometry, use 32 sectors, 1 surface, 2 reserved blocks, and a 512-byte block size. Boot from your clean AmigaOS system disk.
3. In Workbench, open **BCWBInstall → BestClassicWB** and double-click **BCWB**. From Shell, you can run:

   ```text
   CD BCWBInstall:BestClassicWB
   Execute BCWB
   ```

4. Type **Y** and press Enter. Wait for **Installation complete**.
5. Detach the installer HDF and reboot from your system disk.

The installer copies BestClassicWB to `SYS:` directly from the HDF.

### Install from the ZIP

1. Download `BestClassicWB.zip` from the latest [release](https://github.com/kouts/best-classic-wb/releases) and copy it to your Amiga.
2. Unpack it **on the Amiga with Amiga UnZip**, available on Aminet under `util/arc`. Choose a partition with enough free space, or RAM Disk if you have enough memory.
3. Open the unpacked `src/BestClassicWB` drawer and double-click the **BCWB** icon. Follow the prompts and restart when installation is complete.

For example, if the ZIP is on a partition called `Work:` and `UnZip` is available in your Shell command path:

```text
MakeDir Work:BCWB-install
UnZip -oq Work:BestClassicWB.zip -d Work:BCWB-install
```

Then open `Work:BCWB-install/src/BestClassicWB` and start the BCWB icon. Substitute your own partition and archive paths. UnZip preserves the Amiga file flags in the archive. If another unpacker doesn't preserve them, the installer detects this and repairs the flags, which takes longer.

### Installing with limited RAM

You don't need to unpack into RAM Disk. Unpack onto a hard-disk partition instead; it can be the system partition if it has enough space. Allow space for the ZIP, the unpacked files and the installed files, plus filesystem overhead. For this release the ZIP is about 20 MiB and unpacks to about 42 MiB; installing also copies the payload to `SYS:`. If you unpack on the system partition, the unpacked and installed copies coexist until you remove the unpacked copy after a successful installation.

You can use either installer to prepare an Amiga hardfile or drive in WinUAE. Back up a physical drive before connecting it to WinUAE, verify that you selected the correct drive, and test the prepared system on the target Amiga.

## Updating an installed system

**BestClassicWB 2.5.0 is the first version that supports in-place updates.** If you use 2.4.0 or earlier, back up your system and follow the [fresh installation instructions](#installation) on a clean AmigaOS 3.2.2.1 disk. The full ZIP and HDF installers are for fresh installations only.

On 2.5.0 or later, open **System → BCWBUpdate** in Workbench. Check the installed version at the top of the window, then choose how to update.

- **Check online** uses your existing [network connection](#networking). Set the Amiga clock correctly for HTTPS. If updates are available, choose **Download** to verify them and see the installation preview.
- **Open local LHA** lets you select an update or Service Pack that covers your installed version. Get the archive from [GitHub Releases](https://github.com/kouts/best-classic-wb/releases) and leave it packed. SHA-256 checks detect damage. Offline archives have no publisher signature.

Choose **View file details** to see which files will change. Updates can replace or remove files you customized. Check the space estimate, back up your disk and close other applications before choosing **Install**. Leave **Back up affected files** selected. If BCWBUpdate replaces itself, reopen it and check online again or select the same Service Pack to continue.

Select **Help** or double-click `SYS:Locale/Help/BCWBUpdate.guide` to read the [AmigaGuide manual](native/BCWBUpdate/BCWBUpdate.guide) offline. If your copy predates the Help button, use the linked manual. The separate [recovery guide](docs/BCWBUpdate-Recovery.txt) is installed at `SYS:Locale/Help/BCWBUpdate-Recovery.txt`.

## Building a test ZIP

Install the Python dependencies with `python -m pip install -r tools/package-requirements.txt`, then run from the project root:

```sh
python tools/distribution.py build --output tmp/winuae-mount/BestClassicWB.zip
```

The builder reads the checked-out `src` files and package manifests, verifies payload checksums, and writes a ZIP plus a `.sources.json` ledger. Choose an unused output name, or move both files from a previous build first. For a WinUAE directory mount, copy `src/BestClassicWB/BCWB_Files/C/unzip` to that directory as `UnZip`.

## Networking

AmiNetXDuo is installed with networking off at boot. Open **OS3.2 → Prefs → NetPrefs** to create and start an interface. The **Internet → AmiNetXDuo** drawer contains NetSwitch, NetMeter, the guide, and DHCP templates for CNet, 3C589 and Prism2 PCMCIA cards plus the A2065 Ethernet adapter.

For A600 and A1200 PCMCIA setup, see the [wired and wireless quick guide](src/BestClassicWB/BCWB.readme.txt). The installed copy is in `SYS:Locale/Help/BCWB.readme.txt`. BCWB includes drivers for wired CNet and 3Com 3C589 cards and for compatible wireless cards supported by [Prism2 2.9](https://ftp.fau.de/aminet/driver/net/prism2v2.readme).

In WinUAE, the `A2065-DHCP` template uses the emulated A2065 with the bundled `anxnet.device`. Use `NetShutdown` to stop networking.

## Thanks to

`Bloodwych` for creating ClassicWB (http://classicwb.abime.net/).  
`Gulliver` for creating BestWB and also for all the help (http://lilliput.amiga-projects.net/BestWB.htm).  
`KKR75` for providing icons.

## The idea

BestClassicWB was created primarily because I wanted to have the AmigaOS 3.9 style icons look in AmigaOS 3.2 and I also wanted to have a pre-configured environment with some useful programs and utilities.  

It has taken inspiration from [ClassicWB](https://classicwb.abime.net/) and [BestWB](http://lilliput.amiga-projects.net/BestWB.htm), but it's not a direct replacement for either of them, 
meaning it doesn't have exactly the same features or programs.

## How to contribute

I would like to keep BestClassicWB as minimal as possible so I don't plan to add additional programs or features unless there's a really good reason to do so.
If you want to contribute to BestClassicWB, you can do so by creating an issue or a pull request.
If you are adding a new program, you have to include an icon in AmigaOS 3.9 style format, and if you are adding a new feature, it has to be something that is really useful and not just a personal preference.
Sometimes new versions of programs are not always better, so we will have to evaluate each case. The target Amiga spec for BestClassicWB is A1200/030 with some fast RAM, so any changes proposed should be tested on that (or similar) configuration and make sure that it doesn't slow down the system.
