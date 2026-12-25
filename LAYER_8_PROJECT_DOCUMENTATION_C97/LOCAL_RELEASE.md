# Local Release

Run from the Project that owns the production port. Put Rustup's Cargo on
`PATH` for the host Atom and Graph loader builds.

```sh
./LAYER_6_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_local
```

Pass `--status`, `--continue`, or `--abort` to control a run.

## Beta-only cutover gate (not enabled yet)

The candidate release policy is `AN-S-4737@3`. After Static passes, require
the real local query and Atom effect checks before Docker. The remaining
registered local checks may overlap the build. On non-production ports,
run a short two-Project packaged smoke with inline read-only queries and Atom
lifecycle calls, then a live-Project canary limited to temporary Atoms in an
existing admitted fixture Component. Verify cleanup before replacing production
with the exact tested image. No saved SQL, retained Results, pagination,
export, Console, or old full packaged E2E suite is part of this MVP.

Do not use the existing Current-only release command as a Beta fallback.
The Beta cutover is blocked if the candidate lacks required MCP tools or
if the supported Beta gate and promotion path are not wired.

The Beta candidate builder, `ENGINE_STUDIO_BETA_C200/ENGINE_RUNTIME_C201/build_beta_candidate.sh`,
runs configured Static (`--phase static --beta-source-scope`) and then
`local_mcp_tool_gate` before it invokes Docker. Run from a clean, committed
source checkout. It records `source.revision`, `static.log`, and `static.exit`,
and uses the extracted Git archive for both gates and the Docker context. It
does not change your checkout. It takes a verified host-native startup bundle, the Linux Canon
build context, an image tag, and a fresh evidence directory. Use a host Python
with the Engine dependencies installed (`ENGINE_PYTHON` overrides the default
Studio virtual environment). When the host C202 binary needs an explicit
DuckDB library path on macOS, set `BETA_HOST_DYLD_LIBRARY_PATH`. The gate starts
the production launcher against disposable Projects and requires the exact MCP
catalog, real inline query rows, and all four Atom effects. The wrapper does
not replace the remaining registered Beta checks, the short packaged smoke,
or the live-Project canary.
After a successful build, pass the full ID recorded in `image.id` to the
packaged smoke runner:

```sh
sh "$BETA_RUNTIME/tests/run_orbstack_smoke.sh" "$IMAGE_ID" "$SMOKE_EVIDENCE" "$SMOKE_PORT" --require-tools
```

`BETA_RUNTIME` is the `ENGINE_RUNTIME_C201` directory above. Tool-effect smoke
does not accept an image tag.

### Stage 1 scope and outstanding gates

- Bring up the Active Model and Active Studio Beta declarations, including
  every Template used by at least one Active Atom in those scopes. Defer
  archived migration and unused Templates. Keep archival carriers and
  lifecycle Drafts intact; the Active Canon selection does not stop the MCP
  lifecycle tools from producing Drafts.
- The host launcher binds `query_run` through the selected Project's native
  RO adapter. DuckDB admits one parsed `SELECT`, including CTEs, and rejects
  write statements. Stage 1 has no separate external-read filter. The native
  two-Project host result is not an OrbStack image or live canary result.
- The full C211 staging request exceeded C202's original frame limit
  (`AN-T-4520`). The private Beta path does not set fixed RAM, CPU, or disk
  quotas or byte budgets for complete staging and projection. Static checks
  for these caps. The public MCP envelopes and inline-result contract remain
  bounded. A disposable native rehearsal has now committed the full C217
  inventory and C214 Structure, including the typed Active identities.
  The packaged smoke and live canary still need to run. C200 is declared under the
  Project as the unordered, multi-process root Runtime `ENGINE_STUDIO_BETA`.
  Rebuild the paired Model and Canon bundle from Active sources after the move.
- Do not use a smaller fixture as the live canary or promote a readiness-only
  image. Keep production unchanged until the release gates pass; failed or
  uncertain writes are not replayed, and this flow adds no rollback.

## Existing Current flow

1. Commit pending changes and freeze a private checkout at the candidate
   version. Keep the Project you started from as the delivery target.
2. Prepare prerequisites, run Preflight, and validate inputs.
3. Run Static, then run Dev E2E and build the image in parallel. Dev E2E
   starts a fresh database and checks the API. It runs the Console and MCP
   suites when their inputs change or the comparison is unavailable.
4. After both pass, run packaged smoke on a temporary port. Verify that
   it reuses the Dev E2E database.
5. Replace the target runtime on its production port. Wait for Ready and
   finish by purging unused Anechoic images. Keep the new production
   image and its predecessor. Record the cleanup outcome in the receipt.

Edit [test_gates.toml](../LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_gates.toml)
to change gates for new runs. Functional, Unit, Console, and the full image
suite are off by default. Use a host that can launch Chromium.

In the same file, set each Static group's `status` to `off`, `warning`,
or `error`. A check uses `default` to inherit the group status, or sets
its own status. The source checkout supplies these settings.

The size group warns above 150 statements per Module, 25 per function,
four nested control-flow levels, or five explicit parameters.

`technical_debt = "report"` adds a Python Technical Debt Index to Static.
It measures first-party Python files from the source inventory on each run,
using the standard library only. It reports the file counts, average
Maintainability Index (MI), total cognitive complexity, and normalized debt
from MI, cognitive complexity, nesting, maximum cyclomatic complexity, and
token entropy. Their respective weights in the score are 45%, 30%, 10%, 10%,
and 5%. Lower is better. Its Python AST and token measurements can differ
from Pi Lens, and scores from partial scans are not comparable to full scans.
The JSON result is `size_and_complexity/technical_debt.json`. The score never
fails Static; set `technical_debt = "off"` to omit the report.

Each Test Suite command writes JSON results and logs under
`.anechoic_tmp/test_runs/YY-MM-DD_HH-MM-<run-id>/<group>/`.
Local Release writes them in the target checkout.
Read `overview.json` in the Run folder for counts and status. Green means
clean, yellow means warnings only, and red means at least one error.
Yellow passes the gate. Static checks suite membership, settings, and
the report format.

Both default canaries use the Project's Current and Draft files with a seeded
Archived revision. Use `verify-image` to check the full Project Archive.

## Options

| Option | Use |
| --- | --- |
| `-h`, `--help` | Show CLI help. |
| `--project-root <path>` | Select the Project checkout. For status, continue, or abort, select the target that owns the run. Defaults to the launcher checkout. |
| `--run-id <id>` | Set a run ID at start or select a recorded run. Start generates one when omitted. |
| `--engine orbstack\|docker` | Select the container engine. Defaults to OrbStack on macOS and Docker elsewhere. |
| `--status` | Show progress, phase timings, logs, and outcome. |
| `--compact` | Print the result, recorded candidate and gates, and the full launcher log path. Default. |
| `--verbose` | Print the full release result and progress. |
| `--continue` | Continue with recorded options. Matching passing checks are reused. |
| `--resume` | Resume with an explicit run ID. Use `--continue` for normal operation. |
| `--abort` | Request a stop before delivery starts. |
| `--prepare-environment` | Provision test prerequisites and run Preflight. |
| `--target-project-root <path>` and `--source-revision <full-sha>` | Release a pinned commit from a clean source checkout to another Project. Pass both. |
| `--base <full-sha>` and `--changed-path <file>` | Release selected files against a base commit. Pass both and repeat `--changed-path` for each repository-relative file. |
| `--suite off\|full\|fast` | Override Host Functional. Fast selects Test Packages with failures in the last seven days and a reproducible 10% sample of the rest. |
| `--image-mode refresh\|existing` | Select the candidate image mode. Default `refresh`. Both use checked-in build assets. |
| `--test-module <path>` | Select a repository-relative test module for focused validation. Repeat as needed. |

Choose at most one action flag. After a gate failure, fix the cause in the
reported source checkout, commit the fix there, and continue from the target.
Delivery pins the accepted revision.
