const { copyFileSync } = require("node:fs");

exports.prepare = async (_, { branch, lastRelease, nextRelease }) => {
  const { verify } = await import("./release_asset.mjs");
  const record = verify(nextRelease.version);
  if (branch.name !== "main" || (record.previous ?? "2.4.0") !== lastRelease.version) {
    throw new Error("Staged media must follow the previous stable release on main.");
  }
  const { checkHistory } = await import("./publish_catalogue.mjs");
  await checkHistory(record);
  copyFileSync("release/BestClassicWB.zip", "BestClassicWB.zip");
  copyFileSync("release/BCWBInstall.hdf", "BCWBInstall.hdf");
};
