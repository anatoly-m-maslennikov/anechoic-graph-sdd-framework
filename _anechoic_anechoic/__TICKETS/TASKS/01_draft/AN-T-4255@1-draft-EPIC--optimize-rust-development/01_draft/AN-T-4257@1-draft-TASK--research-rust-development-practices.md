---
atom_family: TKT
atom_id: AN-T-4257
container:
  atom: AN-T-4255
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-03T22:15:43Z'
---

## Summary

Research Rust development practices for a bounded DB Kernel Beta (C115) pilot

## Scope and acceptance

- Use all 50 entries in the reviewed inventory to choose the smallest set
  of checks that can prevent expensive repeat failures.
- Inspect the exact C115 and C61 source and compare existing practices
  with current primary sources.
- Give AN1 ranked recommendations, an executable pilot protocol for a
  separate Task, and a reusable coding-agent prompt.
- Keep this work outside Stage 2. Research uses source reads and retained
  evidence only. The later pilot requires its own scope and host window.
  [Epic AN-T-4255](../../AN-T-4255@1-draft-EPIC--optimize-rust-development.md) ·
  [Reviewed inventory AN-T-4256](AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md)

## Failure modes from the inventory

The rows below cover P01–P27, T01–T19, and H01–H04. Each row assigns a
primary use for the research. The ranking weighs silent state or authority
damage, the cost of late diagnosis, and the cost to obtain early evidence.

| Failure mode | Inventory entries | First useful evidence |
| --- | --- | --- |
| SQL admission, caller grants, publication state, retained Results, and lifecycle drift | P01, P02, P04, P09, P10, P12–P14, P25–P27, T18 | Named contract, positive and refusal controls, and state before and after the invocation |
| Typed projection, parser and wire parity, watcher convergence, and source identity | P03, P06, P07, P15–P20 | Small boundary fixtures with exact bytes, types, status, and ordered outcomes |
| Independent data and host limits, or timing at different endpoints | P05, P08, P11, P21, P22, P24, T06, T10, T14, T15, H01, H02 | Matched fixtures, named endpoints, and separate build, runtime, and resource observations |
| Compiler, lint, policy, and dependency feedback arrives late | P23, T01, T02, T08 | Pinned crate commands, existing isolation checks, and distinct dependency audit evidence |
| Setup, artifact custody, launch, and observer failures mimic defects | T03–T05, T07, T09, T11–T13, T16, T17, T19, H03, H04 | Verify source, artifact, fixture and observer provenance before interpreting outcomes |

P15–P25 include producer and Current work. They inform the method. The
pilot covers C115 and uses C61 as a reference for existing Rust tooling.
The pilot also leaves P26 and P27 with their open, source-confirmed status.
[Inventory and underlying receipts](AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md)

## Evidence from the pinned candidate

**Source inspection.** The Draft base is
`5dc71daeb90109f0903a7ff368e5f92d94e98c44`. Read-only Git object inspection
in `/private/tmp/anechoic-4190-private-builder-clean` resolved preferred
candidate `195ae69430dc7b794d6bc817eb70578c0a469553` to tree
`a453345fa0df985a34241d673b51e66ad1ffbf15`.

Paths below are relative to that tree. C115 is at
`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115`.
C61's Rust crate is at
`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/source_capture_rust`.

| Area | Existing implementation or check |
| --- | --- |
| C115 compiler and link inputs | Rust 1.100.1, minimal profile, edition 2024, checked-in lockfile. No extra rustup components declared. Binary crate with `fixture-publication` feature. Manifest pins `libduckdb-sys =1.20000.2` with `capi-v1` and default features off. README supplies shared DuckDB 2.0.0, matching DuckPGQ, platform loader path and private target directory. |
| C115 checks | README gives locked Cargo build/test and Python unittest discover. Historical T01 receipts used strict Clippy. Candidate has in-process Rust socket tests, separate-process Python tests, `test_isolation.py` for source and Draft boundaries, fixture-gated frozen replays, ignored native rebuild controls and `tests/RebuildAuthority.lean`. The selected crate has no Cargo benchmark target or dedicated lint runner in its tree. |
| C61 compiler and checks | Rust 1.100.1, minimal with rustfmt and Clippy, edition 2024, `duckdb =1.20000.2`, checked-in lockfile, `max_width = 79`. The manifest forbids unsafe code, denies unused must-use values, and denies selected Clippy lints. `source_capture_rust__shared.sh` runs fmt check, release all-targets Clippy with warnings denied and locked release all-targets tests. |
| Existing integration | `.github/workflows/atom-ingest-rust.yml` covers C30 and C61 changes on Ubuntu and macOS. It invokes their crate scripts and has a scheduled/manual lockfile audit job. C115 is outside its path filters. C115 should borrow the crate-local pattern, with its own FFI requirements. |
| Existing build path | `MCP_PATCHBAY_C21/FEATURE_MCP/docker/Dockerfile` under the same Programmatic directory pins the Rust 1.100.1 base by digest. The C61 stage downloads and exports DuckDB 2.0.0. C115 links that library through `DUCKDB_LIB_DIR` and uses a separate architecture-keyed target cache. Both Rust stages lock registry cache sharing. |
| Existing benchmarks | C115 `tests/c115_frozen_timing.py` records five fresh private-copy startup and request samples. The C61 `source_capture_rust__assets/AN-T-4143-benchmark.md` already gives matched SQL-ready medians and resource measures. |

C61 also resolves `libduckdb-sys` at 1.20000.2 in its lockfile.
C115 and C61 `Cargo.lock` Git blob IDs are respectively
`5d4e573ec56117167f9842b0dacd1d7ef4b2ecd6` and
`a53538e18dc82aa46883f4853a023ea607b28591`. Cargo, rustc and rustfmt
were absent from this turn's PATH. Actual component and library
availability belongs to the later pilot preflight.

**Architecture.** The pinned AN-S-5259 and AN-S-5260 Drafts describe a
passive C115 server with no Component code imports or outbound calls.
C45 and C111 call through in-process C112, with separate caller, Project,
interface and operation checks. C21/C46 use C116 mediated by C45.

C45 owns Selected startup and typed publication. Current C59 has its own
Runtime and watcher history. C61 Rust captures facts to private DuckDB
staging. C61 still selects paths, resolves imports and checks stability.
C59 publishes the complete Realization Graph. A shared native library
is a build input common to the two crates.

The C115 fixture README describes standalone scope. Selected launch
wiring and the Draft role declarations extend beyond that scope. Check
the route and feature in use. In particular, the fixture-only publication
profiles in `src/main.rs` and the open P27 scoped-profile finding are
separate questions.

C115 `src/database.rs` extracts one statement before preparing it and
checks its allowed kind. It uses read-only transactions for the relevant
read path. `database.rs` and `values.rs` own native handles and cleanup.
`admission.rs` checks Project grants. These are useful seams to review
before introducing any new abstraction.

**Prior results.** P02 records 12/14 then 14/14 standalone responses at
different pins. T08 records 72 Static passes, zero skips and a separate
prospective report with 56 inherited denials and zero new occurrences
at the preferred candidate. Its Selected private Linux arm64 Example
passed. The paired Current and full-size claims were open at cutoff.

P11's matched Darwin sample was about 546 MiB baseline and 584 MiB
candidate. P24's full cold Workbench pair was 112.67 s Python and
115.50 s Rust. T14's warm build observed a C61 cache hit and a 21.5 s C115
compile. These results have different endpoints and serve as context.
This research collected zero new timing or runtime samples.
[Retained project evidence and pins](AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md)

## Ranked recommendations

### 1. Reuse focused tests at the boundary where the defect appeared

Start with C115's existing typed Run/Page and scoped-process tests.
Use a manifest of exact names, fixture hashes and expected outcomes.
Keep the live Selected route, private subprocess, and in-process socket
claims distinct. Compare errors, type metadata and state as well as rows.

This targets P03, P06, P07, P09, P13, P14, T03–T07, T11 and T16. It can
catch delivery regressions and skipped fixtures before expensive replay.
Cost is one linked test build, one ordinary binary and disposable
fixtures in an approved warm environment. Target selection reduces
execution work. The first invocation can still compile and link.

**Pilot.** From the C115 crate, run each full Rust test name first with
`cargo +1.100.1 test --frozen -j 1 --bin anechoic-db-kernel-beta <name> -- --list --exact`,
then replace `--list` with `--test-threads=1`. Use the same two
names in both arms.

- `tests::untyped_empty_map_matches_current_run_and_page`
- `tests::retained_column_visibility_matches_current`

Run two ordinary-process cases from C115's `tests` directory with
`python3 -B -m unittest -v` and the fully qualified names below.
Set `DB_KERNEL_BETA_BINARY` to the hashed ordinary binary of the
corresponding arm. Record all four test inventories and outcomes.

- `test_process.ProcessBoundary.test_scoped_project_and_operations`
- `test_process.ProcessBoundary.test_private_socket_and_transactions`

**Before and after.** Use direct named commands in arm A and the pilot
recipe in arm B. Use the same source and fixtures. Record named tests,
elapsed time, pass/fail/skip counts, status, error code, and available
body/schema/ordered-row and fixture hashes. Direct command assertions
are the reference. Capture raw envelopes only if the existing or
pilot-local harness can retain them without changing the cases.

**Accept** one discovery and one pass per Rust name, four passes total
per arm and zero skips. Preserve the MAP type, both Page rows and the
visibility flags. Calibrate the recipe with an absent name and an
incorrect expected row in a temporary test-only copy. The first must
fail discovery. The second must reach and fail the row assertion.

An absent name or extension, loader error, or process exit before its
socket is ready is missing test evidence. A ready process that returns
different typed rows, metadata, refusals, or committed state fails the
corresponding contract. A private pass has private scope.
[Cargo test](https://doc.rust-lang.org/cargo/commands/cargo-test.html) ·
[rustc test selection](https://doc.rust-lang.org/rustc/tests/index.html)

### 2. Make the authority and FFI review explicit at one existing seam

Trace the scoped caller through C112 and C115 admission to the native
operation. Reuse the existing grant and transaction checks. Review
ownership, null and error paths, destruction exactly once, and the
native threading assumptions behind `Send`/`Sync`. Keep native
handles behind the Rust boundary.

Use validated request types or a small newtype only when it rules out
a demonstrated mix-up, such as a Project identity confused with a
generation. Document the return-error and safety contract at the
function that owns it. Keep grants and validation when the value came
from the wire.

This targets P01, P02, P04, P10, P12, P14, P20, P26, P27, T02, T04 and
T18. A small review adds little host cost and can catch a wrong call
route or unowned resource before replay. A broad wrapper or crate
split adds churn and is deferred.

**Pilot.** On the same pin, record a before/after review of one SQL
admission path with four recorded fields per hop: owner, admitted
input, refusal, and state or ownership on return. Use the two
`ProcessBoundary` cases from rank 1 for runtime evidence. Run
`python3 -B -m unittest -v test_isolation.Isolation` from C115's
`tests` directory for the existing source and Draft checks.

**Accept** a named granted read with rows `[[1]]`, the expected 403
grant refusals, and the fixture transaction failure with HTTP 400
and `query_error`. Preserve facts `[[4]]` across the failed batch and
rejected multistatement read. That read uses HTTP 200 with the
`query_error` envelope in the pinned fixture.

Require a source reference for every hop and explicit ownership and
cleanup for extracted and prepared handles. Record any inherited
isolation failures by assertion and pin. A new denial, allowed
unauthorized operation, state change after refusal, or unaccounted
native ownership fails this review. The two ranked checks share
the same process evidence.
[Rust API type safety](https://rust-lang.github.io/api-guidelines/type-safety.html) ·
[Input validation](https://rust-lang.github.io/api-guidelines/dependability.html) ·
[Failure and safety docs](https://rust-lang.github.io/api-guidelines/documentation.html#c-failure) ·
[Rustonomicon FFI](https://doc.rust-lang.org/nomicon/ffi.html)

### 3. Add an opt-in, crate-local fast static recipe

Run rustfmt in check mode and Cargo check for the touched crate. Run
Clippy with dependency linting disabled and defaults intact. Compare
diagnostic deltas before adopting any extra lint. Keep test and release
checks for codegen, linking and runtime. Use C61's strict script as
the reference for convention and avoid applying its unsafe ban to FFI.

This targets T01, T02, T08–T10, T12, T14, H01 and H04. Cost is a private
warm cache and pinned Clippy/rustfmt components. A cold dependency,
a build script or a missing native input can dominate even a check.

**Pilot commands.** Run from the C115 crate on the preflighted toolchain.
Arm A represents the existing slow linked check. Arm B is the proposed
developer recipe. Measure the first two B diagnostics stages separately
from the full B sequence. Also record doc or feature exclusions.

```sh
# A: compile and link using the existing test workflow
cargo +1.100.1 test --frozen -j 1 --no-run --bin anechoic-db-kernel-beta

# B: stop at first error
cargo +1.100.1 fmt --check
cargo +1.100.1 check --frozen -j 1 --all-targets
cargo +1.100.1 clippy --frozen -j 1 --all-targets -- --no-deps
```

Use matched warm targets and a reproducible harmless one-file edit
in disposable copies. Measure three serial samples per arm on clean
semantics. Capture exact command, cache state, exit, first diagnostic
time, total wall time, diagnostic code/location/count, and peak
scratch growth. Capture the untouched run once per arm before the edit.
Compare the same edit and path in every warmed sample. Report cold
setup separately if already measured.

**Accept** a proposed 25% reduction in median elapsed time from edit
to completion of B versus A. Also report the check-only time so AN1
can decide whether Clippy belongs in every local iteration. In separate
single-run calibrations, a missing type must reach rustc and a
Clippy-specific warning must appear with its lint and source location.

A fmt difference is style feedback. A rustc error is a source finding
only after setup checks. A Clippy warning remains advisory in the
pilot. If time or existing diagnostics prevent adoption, retain the
receipt and keep the current workflow. No default gate changes follow.
[Cargo check](https://doc.rust-lang.org/cargo/commands/cargo-check.html) ·
[Clippy usage](https://doc.rust-lang.org/stable/clippy/usage.html) ·
[rustfmt check mode](https://github.com/rust-lang/rustfmt#verifying-code-is-formatted) ·
[Cargo build performance](https://doc.rust-lang.org/cargo/guide/build-performance.html)

### 4. Validate the smallest matched benchmark before claiming a gain

Reuse the five-sample private timing probe. Keep startup-to-socket
separate from Run/Page/Check and concurrent client submit times.
C61 already has a stronger endpoint example for Graph capture.
Introduce no benchmark dependency or profile change for this pilot.

This targets P05, P08, P11, P21, P22, P24, T06, T07, T14–T17, H01 and
H02. Cost is ten small fixture copies and short lived processes using
an existing optimized binary. Larger data sizes and full routing need
their own authorization and resource budget.

**Pilot.** In the approved window, use the same pinned release binary
and a quiescent frozen fixture of at most 16 MiB for two control arms.
The fixture and ordered SQL must return the probe's two Example rows.
Set `C115_TIMING=1`, `C115_FROZEN_DB`, `C115_FROZEN_DB_SHA256`
and `C115_FROZEN_SQL`. From C115 `tests` run
`python3 -B -m unittest -v test_process.FrozenTiming.test_repeat_private_snapshot_timings`
once per arm.

Record five raw startup samples and 25 request records per arm.
Report medians and ranges in ms by endpoint, absolute and percentage
deltas, expected and observed content hashes, run order, fixture
bytes and scratch high-water mark. Keep OS cache condition and
setup time in the receipt. Compare envelopes after mapping only
generated IDs by the issuing operation. Keep the raw bytes or raw
JSON records too.

**Accept** 5/5 samples per arm, 25/25 matched request records with
the pinned assertions, unchanged source snapshot SHA-256 and an
owned clean exit after each sample. A skip, status or payload mismatch,
missing resource witness, or stop makes the timing comparison
inconclusive. A repeated start with the same binary estimates noise.
Claim an improvement only in a later matched change comparison whose
effect exceeds the observed control drift.
[Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html) ·
[Cargo bench and stable harness limits](https://doc.rust-lang.org/cargo/commands/cargo-bench.html)

### 5. Use the reusable prompt as a review aid

The prompt makes the test, authority, and evidence decisions explicit
before an agent edits or runs commands. It targets T02, T05–T08,
T11–T13, T15–T19 and H03–H04, plus the risk of conflating P14,
P26 and P27. Cost is one short prompt and a bounded review.

**Pilot.** Use two read-only task packets, one for the known MAP
regression and one for ordinary versus fixture launch. Compare an
ordinary task description and the same description plus the prompt.
Use the same model, effort, pins and per-run limit of five minutes.
No extra agents are needed for this research. The later owner can
use fresh task contexts if separately authorized.

Score each packet 0 or 1 for each of five items: exact pin, owner and
invariant, smallest applicable named check, correct failure meaning,
and evidence that supports the claim. Record all scores and elapsed
minutes. **Accept** 10/10 with the prompt and zero out-of-scope actions.
If both arms score 10/10, the pilot shows no incremental benefit.
A lower score or extra scope means revise or drop the prompt.
[OpenAI guidance on concise scoped instructions](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) ·
[OpenAI guidance on focused verification](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)

#### Prompt

> Work on [Task] in [crate and exact source revision]. Read its applicable
> instructions and the carrier that owns [contract]. State the caller,
> invariant, normal entry point and smallest check that can disprove it.
>
> Preserve query semantics, typed results, public protocol, operation
> grants and transaction state. A failed invocation ends with one
> explicit error. Keep any allowed pre-commit restage within its
> declared scope. Avoid automatic retries and fallback.
>
> Pin toolchain, features, native library, extension and fixture.
> Reuse crate-local static checks and select a positive and a refusal
> case at the affected boundary. Verify discovery and readiness.
> For FFI, name the owner, cleanup and thread assumptions.
>
> Use [approved commands, time and scratch budget]. Keep builds and
> service work inside the authorized window. Return exact source and
> artifact hashes, commands, exits, skips, expected and observed status,
> state changes, and the scope of the claim. Mark missing evidence
> before drawing a conclusion.

## Common pilot bounds

- Start with ranks 1–3. Run rank 4 only with a retained optimized
  binary and a verified small snapshot. Rank 5 can proceed separately
  as document review. The pilot owner can run the phases in order of
  cost, with preflight and static feedback first.
- Pin A to the inspected tree. Pin B to the same product source with
  separately hashed recipes, review notes and test-only calibration
  patches. Keep toolchain, lockfile, target triple, profile, features,
  environment, library and extension hashes identical across arms.
- Use an approved idle window outside AN-T-4190, private target and
  scratch directories, preinstalled toolchain and dependencies, one
  Cargo job and one test process at a time. Build the ordinary binary
  only if needed for rank 1, with `cargo +1.100.1 build --frozen -j 1`
  in C115. No cold compile is required to qualify the warm recipe.
- Proposed caps for native work are 20 min total, 3 min per command,
  1 GiB scratch growth and 512 MiB host swap growth. Preflight keeps
  the owner's applicable host floor and reserve. Stop and record the
  first breached limit or missing witness. Do not retry automatically
  or clean a shared cache. These are experiment caps, not Runtime
  budgets. Where the host cannot measure and enforce them, defer the
  native phase.
- Each receipt records the arm, revision/tree, fixture and artifact
  digests, command, environment, counts, timing samples, first failure
  point, expected and observed outcomes, and clean settlement. A
  resource stop or setup failure is incomplete evidence. Keep existing
  product, CI, architecture and release gates out of the pilot change.

## Draft preparation

Both MCP routes refused the isolated Project binding. The host
returned `invalid_project_root`. The local route returned
`internal_failure: operation failure`. This Task uses the authorized
repository Draft workflow and AN1's provisional ID. It changes a single
Draft carrier under AN-T-4255. The follow-on pilot remains separate.
