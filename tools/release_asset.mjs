import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, readdirSync, unlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { plannedRelease } from "./release_version.mjs";

const manifest = "release/manifest.json";
const legacyTools = ["tools/distribution.py", "tools/package.py", "tools/package-requirements.txt"];
const inputs = ["tools", "native/BCWBUpdate", "docs/BCWBUpdate-Recovery.txt", ".gitattributes",
  "package.json", "pnpm-lock.yaml", "release.config.js", ".github/workflows/release.yml"];
const version = /^(0|[1-9]\d{0,8})(\.(0|[1-9]\d{0,8})){2}$/;
const digest = /^[a-f0-9]{64}$/;
const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));
const sha256 = (data) => createHash("sha256").update(data).digest("hex");
const git = (...args) => execFileSync("git", args, { maxBuffer: 16 * 1024 * 1024 });

function buildInputsHash(commit, legacy = false) {
  const tree = git("ls-tree", "-z", commit, "--", "src", ...(legacy ? legacyTools : inputs));
  const catalogue = git("ls-tree", "-z", commit + ":packages").toString();
  const manifests = catalogue.split("\0").filter((entry) => entry.endsWith(".json"));
  return sha256(Buffer.concat([tree, Buffer.from(manifests.join("\0"))]));
}

function requireHash(file, expected) {
  if (sha256(readFileSync(file)) !== expected) throw new Error("Checksum mismatch for " + file);
}

export function assets(record) {
  const files = { "BestClassicWB.zip": record.zipSha256, "BCWBInstall.hdf": record.hdfSha256,
    "BCWB-Inventory.json": record.inventorySha256 };
  if (record.kind === "update") files[`Update-${record.previous}-to-${record.version}.lha`] = record.updateSha256;
  return files;
}

function checkReceipt(record, folder) {
  const { schema, kind, previous } = record;
  const baseline = kind === "baseline";
  const nullable = { previousInventorySha256: baseline, previousCatalogueSha256: baseline,
    updateSha256: kind !== "update" };
  const hashes = ["inventorySha256", "catalogueSha256", "zipSha256", "hdfSha256", "evidenceSha256",
    ...Object.keys(nullable)];
  if (schema !== 1 || !["baseline", "fresh", "update"].includes(kind) || !version.test(record.version)
      || (baseline ? previous !== null : !version.test(previous))
      || hashes.some(key => nullable[key] ? record[key] !== null : !digest.test(record[key]))
      || Object.keys(record).length !== 4 + hashes.length) {
    throw new Error("Missing or invalid verification receipt.");
  }
  const inventory = join(folder, "BCWB-Inventory.json");
  const catalogue = join(folder, "catalogue.json");
  requireHash(inventory, record.inventorySha256);
  requireHash(catalogue, record.catalogueSha256);
  const target = readJson(inventory);
  const plan = readJson(catalogue);
  const step = plan.steps.at(-1);
  if (target.schema !== 1 || target.version !== record.version || !target.entries.length
      || plan.schema !== 1 || plan.latest !== record.version
      || (baseline ? (plan.baseline !== plan.latest || step || plan.enabled !== true || plan.message || plan.packNumber)
        : step?.from !== previous || step.to !== plan.latest || step.fresh !== (kind === "fresh"))) {
    throw new Error("Inconsistent inventory or catalogue for " + record.version);
  }
  if (kind === "update") {
    const file = `Update-${previous}-to-${record.version}.lha`;
    const archive = readFileSync(join(folder, file));
    if (step.sha256 !== record.updateSha256 || sha256(archive) !== step.sha256 || archive.length !== step.bytes
        || step.url !== `https://github.com/kouts/best-classic-wb/releases/download/v${record.version}/${file}`) {
      throw new Error("The verified update does not match the advertised archive.");
    }
  }
}

async function stage(commit, zip, zipVerification, hdf, hdfVerification, folder) {
  if (!/^[a-f0-9]{7,40}$/.test(commit)) throw new Error("Supply the verified Git commit.");
  const changes = git("status", "--porcelain", "--untracked-files=all", "--", "src", ":(glob)packages/*.json", ...inputs);
  const inputsSha256 = buildInputsHash(commit);
  if (changes.length || inputsSha256 !== buildInputsHash("HEAD")) {
    throw new Error("The release build inputs differ from the locally verified commit.");
  }
  const record = readJson(join(folder, "verified.json"));
  checkReceipt(record, folder);
  const planned = await plannedRelease();
  if (planned.version !== record.version || (record.previous ?? "2.4.0") !== planned.previous) {
    throw new Error("The candidate does not match the next stable release and its predecessor.");
  }
  if (record.previous) requirePrevious(record);
  const a = readJson(zipVerification);
  const b = readJson(hdfVerification);
  if (a.status !== "matched" || b.status !== "matched" || a.zipSha256 !== record.zipSha256
      || b.hdfSha256 !== record.hdfSha256 || !digest.test(a.referenceSha256)
      || a.referenceSha256 !== b.referenceSha256) {
    throw new Error("Both installers need matching verification reports from the same reference.");
  }
  requireHash(zip, record.zipSha256);
  requireHash(hdf, record.hdfSha256);
  mkdirSync("release", { recursive: true });
  const files = assets(record);
  for (const name of readdirSync("release")) {
    if (/^Update-[\d.]+-to-[\d.]+\.lha$/.test(name) && !(name in files)) unlinkSync(join("release", name));
  }
  const sources = { "BestClassicWB.zip": zip, "BCWBInstall.hdf": hdf };
  for (const name of [...Object.keys(files), "catalogue.json"]) {
    copyFileSync(sources[name] ?? join(folder, name), join("release", name));
  }
  writeFileSync(manifest, JSON.stringify({ ...record, inputsSha256 }, null, 2) + "\n");
  verify(record.version);
}

function requirePrevious(record) {
  if (sha256(git("show", `v${record.previous}:release/BCWB-Inventory.json`)) !== record.previousInventorySha256) {
    throw new Error("The previous inventory differs from the tagged release.");
  }
}

export function verify(expectedVersion, commit = "HEAD") {
  const { inputsSha256, ...record } = readJson(manifest);
  const legacy = !record.schema && expectedVersion === undefined;
  if (buildInputsHash(commit, legacy) !== inputsSha256) throw new Error("The staged build inputs changed.");
  if (!legacy) {
    checkReceipt(record, "release");
    if (expectedVersion !== undefined && expectedVersion !== record.version) {
      throw new Error("The staged version differs from semantic-release.");
    }
    if (record.previous) requirePrevious(record);
    for (const file of readdirSync("release")) {
      if (file.endsWith(".lha") && !(file in assets(record))) throw new Error("Unverified archive " + file);
    }
  }
  requireHash("release/BestClassicWB.zip", record.zipSha256);
  requireHash("release/BCWBInstall.hdf", record.hdfSha256);
  console.log(legacy ? "Verified legacy media." : "Verified release " + record.version);
  return record;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [command, ...args] = process.argv.slice(2);
  try {
    if (command === "stage" && args.length === 6) await stage(...args);
    else if (command === "version" && !args.length) console.log((await plannedRelease()).version);
    else if (command === "notes" && args.length === 1) writeFileSync(args[0], (await plannedRelease(true)).notes, { flag: "wx" });
    else if (command === "verify" && args.length <= 1) verify(...args);
    else throw new Error("Use version, notes <new-file>, stage <commit> <zip> <zip-report> <hdf> <hdf-report> <verified-folder> or verify [version].");
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
