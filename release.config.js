module.exports = {
  branches: [
    "main",
    {
      name: "beta",
      prerelease: true,
    },
  ],
  plugins: [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    "./tools/prepare_release_asset.cjs",
    [
      "@semantic-release/changelog",
      {
        changelogFile: "CHANGELOG.md",
      },
    ],
    "@semantic-release/npm",
    [
      "@semantic-release/github",
      {
        "assets": [
          { "path": "BestClassicWB.zip", "label": "BestClassicWB.zip" },
          { "path": "BCWBInstall.hdf", "label": "BCWBInstall.hdf" },
          { "path": "release/BCWB-Inventory.json", "label": "BCWB-Inventory.json" },
          "release/Update-*-to-*.lha",
        ]
      }
    ],
    [
      "@semantic-release/git",
      {
        assets: ["CHANGELOG.md"],
        message:
          "chore(release): set `package.json` to ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}",
      },
    ],
  ],
};
