# MiamiDx, Amiga Explorer, DoMIME and PPLoadSeg020 checks

The paired migration checks reproduced execution failures at the stock protection masks. These four batches enable the installed executables in the normal ZIP installer and package catalogue. The runtime checks used disposable copies of the fresh installation in WinUAE 4.10.1 with the A1200 AGA 68020/68882 configuration. The emulator ran with socket emulation disabled and no connected serial endpoint.

## MiamiDx

The installed Shell path opened the MUI window. The startup Miami assign resolved, the GUI preference selected MUI, and the MIAMI.1 ARexx port returned the shipped MiamiDx.default settings path. The launch check ran offline. [Shell window](runtime/miami/miami-shell.png) [Assign and ARexx log](runtime/miami/result/miami.log) [Original comparison](../networking/rebuilt/verification.md#stock-entry-points-and-versions)

## Amiga Explorer

The installed Shell path started the guest server using serial.device unit 0 at 19200 baud. Relaunching it from Shell stopped the resident task. The shipped icon through WBLoad started it again. The test guest had no connected serial peer. [Shell task](runtime/explorer/explorer-shell-tasks.txt) [Stop confirmation](runtime/explorer/explorer-stop-message.png) [Stop task list](runtime/explorer/explorer-idle-tasks.txt) [Workbench restart](runtime/explorer/explorer-workbench-tasks.txt) [Original comparison](../host-transfer-and-mime/rebuilt/verification.md#amiga-explorer)

## DoMIME

The installed Shell command reported a missing profile and returned 20 in the default environment. With the temporary RAM-backed Voyager-format mapping present, it copied the exact 37-byte fixture through the mapped command and returned 0. The test removed the mapping afterward. The default MIME configuration remains an open item. [Guest log](runtime/domime/result/domime.log) [Original comparison](../host-transfer-and-mime/rebuilt/verification.md#domime)

## PPLoadSeg020

The first LoadSeg probes accepted the plain fixture and rejected the packed fixture. The installed command applied the patch and returned 0. After manual activation, both fixtures loaded successfully, and both returned the expected code 7 when run from Shell. [Guest log](runtime/pploadseg/result/pploadseg.log) [Original comparison](../executable-compression-libraries/rebuilt/verification.md#separate-ram-diagnostic)

## Fresh development installation

The local development ZIP installed on a fresh AmigaOS 3.2.2.1 hardfile and booted into Workbench with the installer media detached. The closed OS3.2 inventory matched all 8,689 expected paths, contents, protection masks and comments. The four execute permissions account for the full inventory delta. [Installer completion](completion-check.png) [Cold boot](rebooted-workbench.png) [Inventory and runtime checks](install-verification.json) [Local commits](commits.json)
