# Local Release

Run from the Project that owns the production port. Put Rustup's Cargo on
`PATH` for the host Atom and Graph loader builds.

```sh
./LAYER_6_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_local
```

Pass `--status`, `--continue`, or `--abort` to control a run.

## Default flow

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
