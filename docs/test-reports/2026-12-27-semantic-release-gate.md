# Semantic Release asset gate

On 2026-12-27, checked the workflow and release configuration locally. Main pushes and manual dispatch remain enabled; ZIP verification is no longer a workflow step and the local asset plugin is configured after the commit analyzer and before release preparation plugins. These checks passed.

Called the asset preparation plugin against this checkout's stale staged ZIP. Verification failed with the expected changed-inputs message and preparation did not create a release ZIP. This confirms that a stale asset blocks preparation.

Using the locked Semantic Release dependencies in an isolated temporary installation, ran the actual commit analyzer against representative messages. The reported `chore: consolidate builder test reports` produced no release; `fix:` produced a patch, `feat:` a minor release, and a breaking `chore!:` a major release. All matched expectations.

The checks did not execute Semantic Release end to end or publish a release. GitHub Actions run 52146234569 failed at the earlier workflow verification step before publishing.
