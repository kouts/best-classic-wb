import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { assets } from "./release_asset.mjs";
import { publish } from "./publish_catalogue.mjs";

const hash = data => createHash("sha256").update(data).digest("hex");

test("stage, verify and advertise consecutive stable releases without a remote", async t => {
  mkdirSync("tmp", { recursive: true });
  const cwd = mkdtempSync("tmp/release-test-");
  t.after(() => rmSync(cwd, { force: true, recursive: true }));
  const file = name => join(cwd, name);
  const write = (name, data) => writeFileSync(file(name), data);
  const json = (name, data) => write(name, JSON.stringify(data));
  const read = name => JSON.parse(readFileSync(file(name)));
  const git = (...args) => execFileSync("git", args, { cwd, encoding: "utf8" }).trim();
  const commit = message => {
    git("add", "src", "packages", "release");
    git("commit", "-qm", message);
    return git("rev-parse", "HEAD");
  };
  const cli = (args, failure) => {
    const result = spawnSync(process.execPath, [join(import.meta.dirname, "release_asset.mjs"), ...args],
      { cwd, encoding: "utf8" });
    if (failure) {
      assert.notEqual(result.status, 0);
      assert.match(result.stderr, failure);
    } else assert.equal(result.status, 0, result.stderr);
    return result.stdout.trim();
  };
  git("init", "--quiet", "-b", "main");
  git("config", "user.name", "Local test");
  git("config", "user.email", "test@example.invalid");
  git("config", "commit.gpgsign", "false");
  git("config", "core.hooksPath", ".empty-hooks");
  for (const dir of ["src", "packages", "release", "candidate"]) mkdirSync(file(dir));
  json("packages/a.json", {});
  commit("chore: base");
  git("tag", "v2.4.0");
  cli(["version"], /No stable release/);
  const releases = {};
  let live, branchExists = false, writes = 0;
  const api = async (route, method, data) => {
    if (route.startsWith("/releases/")) return releases[route.split("/").at(-1)];
    if (route === "/git/ref/heads/updates") return branchExists;
    if (route === "/git/refs") {
      assert.equal(method, "POST");
      branchExists = true;
      return {};
    }
    if (route === "/contents/catalogue.json?ref=updates") {
      return live && { content: Buffer.from(JSON.stringify(live)).toString("base64"), sha: "old" };
    }
    assert.equal(route, "/contents/catalogue.json");
    assert.equal(method, "PUT");
    assert.equal(data.sha, live ? "old" : undefined);
    assert.ok(branchExists);
    live = JSON.parse(Buffer.from(data.content, "base64"));
    writes++;
  };
  let prior = null;
  for (const [kind, version] of [["baseline", "2.5.0"], ["update", "2.5.1"], ["fresh", "2.5.2"]]) {
    const previous = prior?.version ?? null;
    write("src/payload", version);
    const head = commit((previous ? "fix" : "feat") + ": build " + version);
    assert.equal(cli(["version"]), version);
    cli(["notes", "notes-" + version]);
    assert.ok(readFileSync(file("notes-" + version), "utf8").includes("build " + version));
    const plan = live ? structuredClone(live) : {
      schema: 1, baseline: version, enabled: true, message: "", packNumber: 0, steps: [],
    };
    plan.latest = version;
    const name = `Update-${previous}-to-${version}.lha`;
    const archive = "test archive";
    const update = kind === "update";
    if (previous) plan.steps.push({ from: previous, to: version, notes: "", fresh: !update,
      ...update && { sha256: hash(archive), bytes: archive.length, updater: false,
        url: `https://github.com/kouts/best-classic-wb/releases/download/v${version}/${name}` } });
    if (update) write("candidate/" + name, archive);
    json("candidate/catalogue.json", plan);
    const inventory = { schema: 1, version, entries: [{ path: "Tools" }] };
    json("candidate/BCWB-Inventory.json", inventory);
    const record = { schema: 1, version, previous, kind, evidenceSha256: hash("evidence"),
      inventorySha256: hash(JSON.stringify(inventory)), catalogueSha256: hash(JSON.stringify(plan)),
      previousCatalogueSha256: live ? hash(JSON.stringify(live)) : null,
      previousInventorySha256: prior?.inventorySha256 ?? null, updateSha256: update ? hash(archive) : null };
    for (const type of ["zip", "hdf"]) {
      write(type, type + version);
      record[type + "Sha256"] = hash(type + version);
      json(type + ".json", { status: "matched", referenceSha256: hash("reference"),
        [type + "Sha256"]: record[type + "Sha256"] });
    }
    const stage = ["stage", head, "zip", "zip.json", "hdf", "hdf.json", "candidate"];
    json("candidate/verified.json", { ...record, evidenceSha256: null });
    cli(stage, /receipt/);
    json("candidate/verified.json", record);
    write("src/payload", "drift");
    cli(stage, /inputs differ/);
    write("src/payload", version);
    cli(stage);
    cli(["verify", "3.4.5"], /semantic-release/);
    if (update) {
      write("release/" + name, "changed");
      cli(["verify"], /archive/);
      write("release/" + name, archive);
    }
    cli(["verify", version]);
    assert.equal(read("release/manifest.json").version, version);
    const tag = "v" + version;
    commit("chore: stage");
    git("tag", tag);
    await publish(record, plan, null, api);
    await assert.rejects(publish(record, plan, head, api), /No published/);
    releases[tag] = { tag_name: tag, assets: [] };
    await assert.rejects(publish(record, plan, head, api), /asset/);
    releases[tag].assets = Object.entries(assets(record)).map(([name, digest]) =>
      ({ name, state: "uploaded", digest: "sha256:" + digest }));
    const pinned = releases[tag].assets.at(-1);
    const original = pinned.digest;
    pinned.digest = "sha256:" + hash("different upload");
    await assert.rejects(publish(record, plan, head, api), /asset/);
    pinned.digest = original;
    if (live) {
      live.latest = "4.5.6";
      await assert.rejects(publish(record, plan, head, api), /history/);
      Object.assign(live, { latest: previous, enabled: false, message: "Paused", packNumber: 5 });
    }
    const before = writes;
    const conflict = (route, method, data) => {
      if (method === "PUT") throw new Error("Catalogue conflict");
      return api(route, method, data);
    };
    await assert.rejects(publish(record, plan, head, conflict), /conflict/);
    assert.equal(writes, before);
    await publish(record, plan, head, api);
    assert.equal(live.latest, version);
    assert.equal(live.enabled, !previous);
    if (previous) {
      assert.equal(live.message, "Paused");
      assert.equal(live.packNumber, 5);
    }
    await publish(record, plan, head, api);
    assert.equal(writes, before + 1);
    prior = record;
    t.diagnostic("Verified " + kind + " " + version + " and idempotent retry");
  }
  write("src/payload", "future change");
  commit("chore: update build inputs after tagging");
  cli(["verify", prior.version], /build inputs changed/);
  const moduleUrl = new URL("./release_asset.mjs", import.meta.url).href;
  execFileSync(process.execPath, ["--input-type=module", "-e",
    `import { verify } from ${JSON.stringify(moduleUrl)}; verify("2.5.2", "v2.5.2")`], { cwd });
  t.diagnostic("A later input change blocks a new release but permits a verified tag retry");
});
