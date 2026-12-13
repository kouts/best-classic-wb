# First integrated post-migration development install

The local development branch includes the four tested UnADF, UnTAR, DMS and rawread binaries and applies the 18 verified execute permissions during the normal BCWB installation. DMS and rawread are in both groups. The development ZIP used the current package inputs, the checked shipment layout and the updated installer. It differs from the original ZIP at the installer and four executables.

WinUAE 4.10.1 installed it onto a SHA-256-verified copy of vanilla AmigaOS 3.2.2.1 using the A1200 68020/68882 reference profile. A new WinUAE process reached Workbench with Reference detached, and the task snapshot included TitleShadow. The closed OS3.2 volume matched all 8,689 expected entries. The diff from original stock contains exactly 20 changed paths and zero added or removed entries across the compared fields. [Installer completion](completion-check.png) [Cold Workbench](rebooted-workbench.png) [Closed install comparison](install-verification.json)

The UnADF and UnTAR updates cover the tested binary behavior. Their command execute permissions are outside this batch. RAR and GZIP dependencies and the Processfile browser profile remain open.

Local commit `c28f2bc` on `rearchitecture/post-migration`.
