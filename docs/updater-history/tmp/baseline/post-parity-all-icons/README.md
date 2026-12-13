# Recursive Workbench icon inventory

Source: fresh installed `tmp/baseline/post-parity-viewfonts-rename/test.hdf`, associated with commit `c6aa727` (the input image was read only). Inventory recursively covers the full volume, not just Programs; this is needed to catch project icons in application trees, startup, settings and other system drawers.

`workbench-icon-inventory.json` contains 672 `.info` entries: 202 Tool, 325 Project, 122 Drawer, 19 Disk, 1 Garbage and 3 alternate/unparsed. The three unparsed files are `Programs/iGame/Extras/Icons/iGame-png-{48,64,120}.info`; each is a PNG image payload, as already observed in the prior audit, rather than a Workbench DiskObject. 24 icons share an identical icon byte hash with another path; the full path sets are included on each record in `duplicateIconPaths`.

For Project icons, 261 contain a Default Tool and 64 do not. Those with Default Tool are associated project/document launch candidates; many open ordinary documents or media in MultiView, TextEdit, More, Voodoo-X or a program rather than being standalone programs. Entries under `Storage/DOSDrivers`, `Devs/DataTypes`, and `Prefs/Env-Archive/Sys` are configuration/association projects, not ordinary app launchers. The JSON intentionally keeps all of them and their exact paths/default tools to prevent confusing them with app icons.

`launcher-candidates.json` lists 463 static candidates: all Tool icons plus Project icons with Default Tool. For Tool icons, double-clicking the icon attempts to launch its same-name target (subject to icon tooltypes). Project icons hand the project file to the icon's Default Tool. Some default tools resolve via assigns or command search paths, so use the Workbench context and verify before interpreting this list as launch proof. No emulator was run; this deliverable is static-only. Candidates with potentially mutating, disk, mount, resident/network or install semantics have a review note.

Run the reusable scanner with the bundled runtime Python and bundled amitools dependency:

```powershell
& 'C:\Users\Kouts\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' `
  tmp\baseline\post-parity-all-icons\inventory_workbench_icons.py `
  tmp\baseline\post-parity-viewfonts-rename\test.hdf
```

An optional second argument chooses the JSON output path. The HDF must be closed while scanning.
