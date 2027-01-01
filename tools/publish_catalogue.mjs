import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { isDeepStrictEqual } from "node:util";
import { pathToFileURL } from "node:url";
import { assets, verify } from "./release_asset.mjs";

const repository = "kouts/best-classic-wb";
const branch = "updates";
const path = "/contents/catalogue.json";

async function github(route, method = "GET", data) {
  const { GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_REF } = process.env;
  if (!GITHUB_TOKEN || GITHUB_REPOSITORY !== repository || GITHUB_REF !== "refs/heads/main") {
    throw new Error("Catalogue publication requires the official main release job.");
  }
  const response = await fetch("https://api.github.com/repos/" + repository + route, {
    method, redirect: "error", signal: AbortSignal.timeout(30000),
    headers: { Authorization: "Bearer " + GITHUB_TOKEN, Accept: "application/vnd.github+json",
      "Content-Type": "application/json" },
    body: data && JSON.stringify(data),
  });
  if (method === "GET" && response.status === 404) return null;
  if (!response.ok) throw new Error(`GitHub ${method} ${route} returned ${response.status}. Retry after review.`);
  return response.json();
}

async function checkAssets(api, version, expected) {
  const release = await api("/releases/tags/v" + version);
  if (!release || release.draft || release.prerelease || release.tag_name !== "v" + version) {
    throw new Error("No published stable release for " + version);
  }
  for (const [name, hash] of Object.entries(expected)) {
    const file = release.assets.find(asset => asset.name === name);
    if (file?.state !== "uploaded" || file.digest !== "sha256:" + hash) {
      throw new Error("Missing or different GitHub Release asset " + name);
    }
  }
}

function history({ schema, baseline, latest, steps }) {
  return { schema, baseline, latest, steps };
}

export async function publish(record, plan, commit, api = github) {
  if (record.previous) {
    await checkAssets(api, record.previous, { "BCWB-Inventory.json": record.previousInventorySha256 });
  }
  if (commit) await checkAssets(api, record.version, assets(record));
  const remote = await api(path + "?ref=" + branch);
  let next = { ...plan };
  if (remote) {
    const current = JSON.parse(Buffer.from(remote.content, "base64").toString("utf8"));
    if (!remote.sha || typeof current.enabled !== "boolean" || typeof current.message !== "string"
        || current.message.includes("\0") || !Number.isInteger(current.packNumber)
        || current.packNumber < 0 || current.packNumber > 0x7fffffff) {
      throw new Error("Review the current catalogue controls.");
    }
    if (isDeepStrictEqual(history(current), history(plan))) return "Catalogue already current.";
    const before = { ...history(plan), latest: record.previous, steps: plan.steps.slice(0, -1) };
    if (!record.previous || !isDeepStrictEqual(before, history(current))) {
      throw new Error("The live catalogue history changed. Review before retrying.");
    }
    next.enabled = current.enabled;
    next.message = current.message;
    next.packNumber = current.packNumber;
  } else if (record.previous) {
    throw new Error("The previous catalogue is unavailable.");
  }
  // Serialize non-ASCII text as JSON escapes for the Amiga parser.
  const text = JSON.stringify(next, null, 2).replace(/[^\x00-\x7f]/g,
    c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0")) + "\n";
  if (text.length > 1024 * 1024) throw new Error("Catalogue too large.");
  if (!commit) return "Release history checked.";
  if (!remote && !await api("/git/ref/heads/" + branch)) {
    await api("/git/refs", "POST", { ref: "refs/heads/" + branch, sha: commit });
  }
  await api(path, "PUT", { branch, sha: remote?.sha, message: "Publish BCWB " + record.version,
    content: Buffer.from(text).toString("base64") });
  return "Updated catalogue for " + record.version;
}

export async function checkHistory(record) {
  return publish(record, JSON.parse(readFileSync("release/catalogue.json")), null);
}

async function refresh() {
  const file = "release/manifest.json";
  const { version } = JSON.parse(readFileSync(file));
  if (!version) return; // Pre-updater checkout.
  if (!/^\d+\.\d+\.\d+$/.test(version)) throw new Error("Expected a stable tag.");
  const tag = "v" + version;
  const git = (...args) => execFileSync("git", args, { encoding: "utf8" }).trim();
  if (!git("tag", "--list", tag)) return; // No new stable release.
  const record = verify(version, tag);
  if (git("show", tag + ":" + file) !== readFileSync(file, "utf8").trim()) {
    throw new Error("The staged manifest differs from the release tag.");
  }
  console.log(await publish(record, JSON.parse(readFileSync("release/catalogue.json")),
    git("rev-parse", tag + "^{commit}")));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await refresh();
