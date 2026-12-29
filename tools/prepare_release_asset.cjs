const { execFileSync } = require("node:child_process");
const { copyFileSync } = require("node:fs");

exports.prepare = () => {
  execFileSync(process.execPath, ["tools/release_asset.mjs", "verify"], {
    stdio: "inherit",
  });
  copyFileSync("release/BestClassicWB.zip", "BestClassicWB.zip");
  copyFileSync("release/BCWBInstall.hdf", "BCWBInstall.hdf");
};
