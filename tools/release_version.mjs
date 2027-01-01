// Use the same pinned semantic-release modules as the main workflow. Calling
// semanticRelease() even in dry-run mode would probe the remote and run plugins.
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import config from "../release.config.js";

export async function plannedRelease(withNotes = false) {
  const entry = import.meta.resolve("semantic-release");
  const load = async (path) => (await import(new URL("./lib/" + path + ".js", entry))).default;
  const getTags = await load("branches/get-tags");
  const last = await load("get-last-release");
  const commits = await load("get-commits");
  const next = await load("get-next-version");
  const plugins = await load("definitions/plugins");
  const [name, options = {}] = [config.plugins[0]].flat();
  if (name !== "@semantic-release/commit-analyzer" || !config.branches.includes("main")) {
    throw new Error("Review local version calculation for the new release configuration.");
  }
  const { analyzeCommits } = await import(pathToFileURL(createRequire(entry).resolve(name)));
  const context = {
    cwd: process.cwd(), env: process.env, logger: { log() {} },
    options: { tagFormat: config.tagFormat ?? "v${version}" },
    nextRelease: { gitHead: "HEAD" },
  };
  const [branch] = await getTags(context, [{ name: "HEAD", type: "release" }]);
  context.branch = { ...branch, name: "main" };
  context.lastRelease = last(context);
  context.commits = await commits(context);
  context.nextRelease.type = await analyzeCommits(options, plugins.analyzeCommits.preprocess(context));
  if (!context.nextRelease.type) throw new Error("No stable release is due at HEAD.");
  const version = next(context);
  const planned = { version, previous: context.lastRelease.version };
  if (withNotes) {
    const [generator, settings = {}] = [config.plugins[1]].flat();
    if (generator !== "@semantic-release/release-notes-generator") throw new Error("Review the release notes plugin.");
    const { generateNotes } = await import(pathToFileURL(createRequire(entry).resolve(generator)));
    context.options.repositoryUrl = "https://github.com/kouts/best-classic-wb";
    Object.assign(context.nextRelease, { version, gitTag: "v" + version });
    planned.notes = await generateNotes(settings, context);
  }
  return planned;
}
