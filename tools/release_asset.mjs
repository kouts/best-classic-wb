import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

const releaseZip = "release/BestClassicWB.zip";
const releaseHdf = "release/BCWBInstall.hdf";
const releaseManifest = "release/manifest.json";
const buildTools = [
  "tools/distribution.py",
  "tools/package.py",
  "tools/package-requirements.txt",
];

function sha256(data) {
  return createHash("sha256").update(data).digest("hex");
}

function buildInputsHash(commit) {
  const tree = execFileSync("git", ["ls-tree", "-z", commit, "--", "src", ...buildTools]);
  const catalogue = execFileSync("git", ["ls-tree", "-z", commit + ":packages"], { encoding: "utf8" });
  const manifests = catalogue.split("\0").filter((entry) => entry.endsWith(".json"));
  return sha256(Buffer.concat([tree, Buffer.from(manifests.join("\0"))]));
}

function readJson(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

function verifiedDigest(file, verification, key, label) {
  const report = readJson(verification);
  const digest = sha256(readFileSync(file));
  if (report.status !== "matched" || report[key] !== digest) {
    throw new Error("The release " + label + " must match a passing local release verification report.");
  }
  return digest;
}

function stage(commit, zip, zipVerification, hdf, hdfVerification) {
  if (!/^[a-f0-9]{7,40}$/.test(commit)) {
    throw new Error("Supply the Git commit used to build and verify the release media.");
  }
  const changes = execFileSync("git", [
    "status", "--porcelain", "--untracked-files=all", "--", "src", ":(glob)packages/*.json", ...buildTools,
  ]);
  const inputsSha256 = buildInputsHash(commit);
  if (changes.length || inputsSha256 !== buildInputsHash("HEAD")) {
    throw new Error("The release build inputs differ from the locally verified commit.");
  }
  const zipSha256 = verifiedDigest(zip, zipVerification, "zipSha256", "ZIP");
  const hdfSha256 = verifiedDigest(hdf, hdfVerification, "hdfSha256", "HDF");

  mkdirSync("release", { recursive: true });
  copyFileSync(zip, releaseZip);
  copyFileSync(hdf, releaseHdf);
  writeFileSync(releaseManifest, JSON.stringify({ zipSha256, hdfSha256, inputsSha256 }, null, 2) + "\n");
  console.log("Staged the locally verified ZIP and HDF.");
}

function verify() {
  const { zipSha256, hdfSha256, inputsSha256 } = readJson(releaseManifest);
  if (buildInputsHash("HEAD") !== inputsSha256) {
    throw new Error("The release build inputs changed. Verify and stage updated media before publishing.");
  }
  if (sha256(readFileSync(releaseZip)) !== zipSha256) {
    throw new Error("The staged ZIP does not match the locally verified release checksum.");
  }
  if (!hdfSha256 || sha256(readFileSync(releaseHdf)) !== hdfSha256) {
    throw new Error("The staged HDF does not match the locally verified release checksum.");
  }
  console.log("Loaded the locally verified ZIP (" + zipSha256 + ") and HDF (" + hdfSha256 + ").");
}

const [command, ...args] = process.argv.slice(2);
try {
  if (command === "stage" && args.length === 5) {
    stage(...args);
  } else if (command === "verify" && args.length === 0) {
    verify();
  } else {
    throw new Error("Use stage <verified-commit> <zip> <zip-verification.json> <hdf> <hdf-verification.json> or verify.");
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
