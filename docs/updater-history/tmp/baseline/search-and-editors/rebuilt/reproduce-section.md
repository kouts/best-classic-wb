## Reproduce the build

Run from the repository root in PowerShell with the existing package environment, 7-Zip and the Amiga LZX CLI on PATH. Use unused output filenames.

```powershell
$python = 'tmp/package-venv/Scripts/python.exe'
$batch = 'tmp/baseline/search-and-editors/rebuilt'
$cache = 'tmp/baseline/distribution-archives'
$stock = 'tmp/baseline/BCWB-v2.1.12-installed.hdf'
$clean = 'F:/BACKUP/My Files/Amiga Forever Files/_kouts/WinUAE Installs/3.2.2.1 Vanilla.hdf'
& $python tools/update_report.py fetch-pinned --archives $cache
foreach ($id in 'filex', 'janoeditor', 'simplefind') {
    & $python tools/package.py build $id --archives $cache --output "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile "$batch/$id-recheck.hdf"
    & $python tools/package.py verify $id --hardfile $stock
}
& $python tools/distribution.py build --stock-zip tmp/baseline/BestClassicWB-v2.1.12.zip --archives $cache --output "$batch/BCWB-recheck.zip"
```

Use the existing install profile as a template and set its writable hardfile to a fresh copy of the vanilla image. Mount the newly built ZIP as `Reference:BCWB.zip` with the same installer wrapper and UnZip. Execute `Reference:Install`, answer Y, reboot to Workbench and close WinUAE before comparing the installed image and the corresponding source ledger.

```powershell
$installed = "$batch/installed-recheck.hdf"
& $python tools/distribution.py verify-install --clean $clean --stock $stock --installed $installed --ledger "$batch/BCWB-recheck.sources.json" --report "$batch/parity-recheck.json"
foreach ($id in 'filex', 'janoeditor', 'simplefind') {
    & $python tools/package.py verify $id --hardfile $installed
}
& $python tmp/baseline/update_package_coverage.py
```

[Install profile](install.uae) [Rebuilt smoke profile](smoke.uae) [Stock smoke profile](stock-smoke.uae) [Guest fixtures](smoke-media/) [WinUAE input](Smoke-Input.ps1) [Smoke output extraction and disk comparison](collect-smoke.py) [Input and evidence hashes](run-inputs.json)
