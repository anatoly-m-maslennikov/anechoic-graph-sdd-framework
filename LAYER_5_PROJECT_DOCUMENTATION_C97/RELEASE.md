# Release commands

- [Local Release script](../LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_local)
- [Public Release script](../LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_PUBLIC_RELEASE_C64/release_public)
- [Image build script](../LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/build_image)
- [Test Gate settings](../LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/test_gates.toml)

Run the scripts from the Project checkout. For the other commands,
use `./LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release <command> [options]`.
Use `--help` for CLI help.

## Default flow

Run [Local Release](LOCAL_RELEASE.md) to verify and install the candidate.
For publication, run `release_public --run-id <id>` to compare the Git
base and head. Review the
evidence, then pass the reviewed JSON to render the PR and Version History
drafts. Publish those drafts through the repository workflow.

## Commands and options

| Command | Use | Options |
| --- | --- | --- |
| `release_local` | Verify and install | [All Local Release options](LOCAL_RELEASE.md#options) |
| `release_public` | Prepare publication evidence or drafts | `--base <ref>` (default `origin/main`), `--head <ref>` (default `amm/dev`), `--content-draft <json-file>` |
| `build_image` | Build the runtime image | `--engine orbstack\|docker` |
| `verify-image` | Build and run image tests and the MCP canary without installation | `--engine orbstack\|docker` |
| `prepare-local` | Prepare a private release checkout | Required `--base <full-sha>`, repeatable `--changed-path <file>`, and `--port <loopback-port>` |
| `run-image` | Plan a container launch, or start it with `--apply` | `--engine orbstack\|docker`, `--host-settings <toml>` or `--mounted-folder <path>`, `--image <ref>`, `--apply`, `--verify-mcp` (requires `--apply`), `--startup-timeout <seconds>`, `--readiness-timeout <seconds>` |

All commands except `run-image` accept `--project-root <path>` (default
launcher checkout) and `--run-id <id>` (required except for `release_local`).
Where supported, `--engine` defaults to OrbStack on macOS and Docker elsewhere.

Use `prepare-local` for an isolated rehearsal. To release to production,
start `release_local` from the production Project. For OrbStack watcher checks, set
`TMPDIR` to a private folder under your home before preparing a rehearsal.
