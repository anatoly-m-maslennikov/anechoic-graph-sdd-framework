---
atom_family: TKT
atom_id: AN-T-4258
container:
  atom: AN-T-4255
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-03T22:26:31Z'
---

## Summary

Pilot Rust development practices on DB Kernel Beta (C115)

## Recommendation to AN1

Use the exact-name, zero-skip recipe for private C115 source-isolation
checks. It caught a missing reverse scan that the standard command reported
with exit 0. The six matched source-check samples establish no speed gain.
The standalone pinned formatter passed. Keep the timed Rust fast recipe
and native qualification open.

[Optimize Rust development Epic](../../AN-T-4255@1-draft-EPIC--optimize-rust-development.md) ·
[Inventory](AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md) ·
[Research and acceptance criteria](AN-T-4257@1-draft-TASK--research-rust-development-practices.md)

## Scope and preflight

- Draft base `32c174e39cae070f9064b00a0c1c86c4db31c4fe`.
- Product pin `195ae69430dc7b794d6bc817eb70578c0a469553`, tree
  `a453345fa0df985a34241d673b51e66ad1ffbf15`, C115 crate tree
  `54c89fb0905ee6b5d09e3e17f01af0450f8bd875`.
- Isolated input from `git archive 195ae69430dc7b794d6bc817eb70578c0a469553`
  in the supplied read-only Git checkout. Extracted to
  `/private/tmp/an4258.nPQS5o/source`. The three dirty C45 files in the
  supplied checkout did not enter the archive.
- Darwin arm64. C115 pins Rust `1.100.1`, minimal profile, edition 2024.
  C115 lockfile SHA-256
  `229e43ab8344236966ecb87c1a7acee4a6a55ffcee541f22524a31e2535478b8`.
- Ran the cheap preflight first. `cargo +1.100.1 fmt --check` exited
  127, `cargo: command not found`. Cargo, rustc, rustfmt, cargo-clippy
  and rustup were absent from PATH. The prior private toolchain path
  exposed no compiler binaries.
- AN-T-4190 owner confirmed its guarded runtime and observer had settled.
  Fresh `/usr/sbin/sysctl -n vm.swapusage` exited 1 with
  `sysctl: sysctl fmt -1 1024 1: Operation not permitted`. The retained
  host guard has AN-T-4190 paths and limits. The owner had no verified
  parameterized guard or sealed default-feature Darwin binary for this
  crate tree.

Order by cost and evidence. Run rank 3 preflight and cheap rank 2 source
checks first. Use rank 1 exact discovery and calibration on those runnable
checks. Defer compilation, linking, and private Rust processes while the
host and artifact prerequisites are missing.

## New evidence on the pin

### Ranks 1 and 3 · Focused source feedback

From C115 `tests`, both arms read identical source using Python 3.15.2 and
ripgrep 15.2.0. They used the same archive and normal OS caches with
bytecode writes disabled. The cache residency was uncontrolled. Commands
ran serially after an initial inventory run.

```sh
/usr/bin/time -p python3 -B -m unittest -v test_isolation.Isolation
/usr/bin/time -p python3 -B "$BB_THREAD_STORAGE/c115-isolation-pilot.py" .
```

| Arm | Wall time in seconds | Outcomes |
| --- | --- | --- |
| A, direct class | 0.85, 0.38, 0.34. Median 0.38 | 3 passes, 0 skips, exit 0 in each sample |
| B, explicit names and count | 0.35, 0.34, 0.36. Median 0.35 | Same 3 passes, 0 skips, exit 0 in each sample |

The interleaved order was A, B, B, A, A, B. The 0.03 s median difference
is within the observed spread. The first A sample was slower. These
are Python source-check timings. The research's linked-Rust comparison
and its 25% threshold remain unmeasured.

The three checks verify Draft identity and declared boundary, absence of
cross-Component imports in C115-owned source, and the reverse scan of
incoming implementation references against the existing packaging allowlist.
Negative controls ran separately and each result was retained.

| Calibration | Observation |
| --- | --- |
| Misspelled selector | A with `-k test_misspelled_identity` ran 0 tests and exited 5 on Python 3.15.2. B with the misspelled exact name exited 1 at discovery and named `test_misspelled_identity`. |
| Same Python with `PATH=/usr/bin:/bin` | A passed 2, skipped 1, and exited 0. B passed 2, skipped 1, preserved the reverse-scan skip reason and exited 1. |
| Temporary wrong expectation in `test_isolation.py:103` | B reached the identity assertion and reported `'C115' != 'C000'`, 2 passes, 1 failure, 0 skips, exit 1. The restored file matched Git blob `ac9a13f56fbbd173625697a1465abd6d0c5bfb16`. |

The reversible workflow change is the private runner in this thread's
storage. It invokes existing tests, requires their exact discovery and
count, and treats a skip as a failed qualification. Stop invoking it to
revert. The Task adds no runner to the product tree or to any default gate.

### Rank 3 · Standalone pinned formatter follow-up

The [official Rust distribution manifest](https://static.rust-lang.org/dist/channel-rust-1.100.1.toml)
matched its published SHA-256
`5b7037aed7436905b9c8ebc5af92554df9e045408a294a8f08f216ff7687d273`.
The `rustfmt-preview` entry for `aarch64-apple-darwin` was available.
The [formatter archive](https://static.rust-lang.org/dist/2026-11-27/rustfmt-1.100.1-aarch64-apple-darwin.tar.xz)
matched the manifest SHA-256
`714c9d5f41eaaaf4b436b0880eec137a19daf98966514eeba435fdb040ea18e1`.

The initial standalone `--version` exited 134 because dyld could not
load `@rpath/librustc_driver-97877d6cb8c2c408.dylib`. The matching
[rustc archive](https://static.rust-lang.org/dist/2026-11-27/rustc-1.100.1-aarch64-apple-darwin.tar.xz)
matched the manifest SHA-256
`48a4996564c1abca4cc127fb6c4a074fa3f30a5a4e28541352410507dd994201`.
Extracted only its driver and `libLLVM.dylib` to the formatter's private
`lib` directory. This used no installer, compiler invocation, global
environment change or shared cache.

The staged executable reported
`rustfmt 1.11.0-stable (20ddd01716 2026-11-25)`. Ran from the archived
C115 crate root. The crate has one implicit Cargo binary target at
`src/main.rs` and uses Rust edition 2024. Rustfmt follows its modules.

```sh
formatter="$BB_THREAD_STORAGE/rustfmt-1.100.1/extracted/rustfmt-1.100.1-aarch64-apple-darwin/rustfmt-preview/bin/rustfmt"
LC_ALL=C /usr/bin/time -p "$formatter" --check --edition 2024 src/main.rs
```

Exit 0, zero diff records and no formatter diagnostics. Wall time was
0.19 s, user time 0.17 s and system time 0.02 s. This is one formatter
sample with uncontrolled OS cache and excludes download and staging.
All 69 tracked C115 crate files matched the pinned Git blobs after the
check. Cargo orchestration, linking and matched Rust timings remain
unmeasured.

The private `rustfmt-1.100.1` directory retains `download.log`,
`manifest-verification.txt`, `runtime-manifest-verification.txt`,
`binary.log`, `runtime.log`, `fmt.stdout`, `fmt.stderr`, `fmt.exit`,
and `pin-verification.txt`. The loader failure is in `binary.log`.

### Rank 2 · Authority and FFI review

The initial check showed that the scoped-process fixture and the Selected
read handle exercise different entry points. This review follows both
through admission and records ownership at the private SQL seam.

Paths are under `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC`. The
C112 source directory is `DATABASE_ADAPTER`. C115 is `DB_KERNEL_beta_C115`.

| Owner and source | Admitted input | Refusal | State or ownership on return |
| --- | --- | --- | --- |
| C112 `read.py:24–52`, `_transport.py:35–61` | Bound absolute socket, Project, caller and operation tuple. C111 `select` opens a typed catalog handle. | Reject wrong socket, Project, caller or surface before transport. | C111 exposes the catalog and Atom-path methods. The handle has no raw SQL `select` or write method. The transport uses the original caller and token. |
| C115 `src/admission.rs:177–269`, `src/main.rs:148–191` | Scoped read verifies caller, token and operation. With a publication binding, C111 uses `/database/lifecycle-catalog` or `/database/lifecycle-atom-path`. The no-publication fixture maps `/database/read` to `select`. | Grant mismatch returns 403 `database_grant_denied` before SQL dispatch. Startup pending returns 503 on normal routes. | No reader acquired on grant refusal. C21/C46 lack direct DB grants. AN-S-5259 and AN-S-5260 describe their mediated C116 route through C45. |
| C115 `src/main.rs:202–238,492–493`, `src/database.rs:131–161` | Private route decodes a Project-bound request, locks one reader, checks statement count and enters a read-only transaction. | Invalid binding or a multi-statement request yields HTTP 200 with `query_error` on the fixture route. A failed rollback disables that Connection for further execution. | Per-Connection mutex serializes access. The read rolls back before return. Local result rows are owned Rust values. |
| C115 `src/database.rs:17–90,103–129,197–211` | Convert SQL to CString, extract exactly one statement, prepare, allow SELECT, then execute and lower rows. | Interior-NUL conversion fails before extraction. Extraction count, prepare status, statement kind or execution errors stop the path. A null prepare error uses the generic native error. | Extraction cleanup runs on non-null count failure and after the prepare call. A non-null failed statement is wrapped and dropped after copying its error. Success and kind refusal use the same Statement drop. ResultSet destroys its native result. Connection disconnects and Database closes on drop. |

`Database` declares unsafe `Send` and `Sync`. `Connection` declares
unsafe `Send` and uses a `Cell`. The reviewed handler uses distinct
connections with mutexes and does not share a prepared handle or result
between threads. This is a source witness to the call pattern. Native
threading assumptions and the DuckDB success-pointer invariants were
not tested in this pilot.

From the archive root, the existing C112 adapter suite ran with the
preinstalled engine Python 3.14.7 and pytest 9.0.2.

```sh
engine_python=/Users/am/Documents/My_Repos/anechoic-graph-sdd-framework/LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine/.venv/bin/python
PYTHONPATH="$PWD/LAYER_4_ENGINE_STUDIO_C14" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  /usr/bin/time -p "$engine_python" -B -m pytest -p no:cacheprovider -v \
  LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_ADAPTER/test_scoped_handles.py
```

Collected 12, passed 12, skipped 0, exit 0, wall 0.48 s. The cases cover
wrong surface, rebinding, the original caller and routes, and preservation
of `workbench_unavailable` on a pre-commit basis read. They stub transport.
C115 runtime admission and DuckDB state require separate native evidence.

### Native phases and test semantics

The four rank 1 cases were inspected in the pinned source. No test
invocation or discovery count exists for them in this pilot.

- `tests::untyped_empty_map_matches_current_run_and_page` compares the
  exact MAP and LIST metadata, one ordered row on Run and one on Page,
  retention of metadata on Page, typed MAP decoding, and rejection of
  a non-string-keyed MAP. `src/main.rs:990–1053`.
- `tests::retained_column_visibility_matches_current` compares column
  visibility flags, empty results, and a later nonempty Page row.
  `src/main.rs:1055` onward.
- `test_process.ProcessBoundary.test_scoped_project_and_operations`
  requires HTTP 200 with `[[1]]` for the granted C111 and HTTP 403 for
  missing or wrong caller, token, Project and operations.
- `test_process.ProcessBoundary.test_private_socket_and_transactions`
  requires HTTP 400 `query_error` on failed batch, HTTP 200
  `query_error` on the multi-statement read and `[[4]]` after both.
  These two Python tests wait for a real C115 socket and require the
  binary and extension directory. They have no skip decorator.

The native discovery and execution commands below remain pending. Use
the C115 crate root for Cargo and its `tests` directory for Python.
Use an isolated warm target and cache, pinned shared DuckDB 2.0.0 and
matching DuckPGQ, and fresh resource admission.

```sh
cargo +1.100.1 test --frozen -j 1 --bin anechoic-db-kernel-beta "$name" -- --list --exact
cargo +1.100.1 test --frozen -j 1 --bin anechoic-db-kernel-beta "$name" -- --test-threads=1 --exact
python3 -B -m unittest -v \
  test_process.ProcessBoundary.test_scoped_project_and_operations \
  test_process.ProcessBoundary.test_private_socket_and_transactions
cargo +1.100.1 test --frozen -j 1 --no-run --bin anechoic-db-kernel-beta
cargo +1.100.1 check --frozen -j 1 --all-targets
cargo +1.100.1 clippy --frozen -j 1 --all-targets -- --no-deps
```

Linked build, incremental edit samples, rustc missing-type and Clippy
diagnostic controls, runtime state and row-assertion calibration all
remain unmeasured. The temporary Python identity mismatch calibrates
only the source-check runner. No native command was retried or replaced
by a different build route.

## Retained evidence

- The Darwin binary with SHA-256
  `f91a095bf3066bce722d561f7af30eae772891e62791670cb85284b7da4d6bcd`
  matches the AN-T-4190 ledger. Its `b3f8ed6e` crate tree equals the
  pinned C115 crate tree. The binary enables `fixture-publication`;
  the default-feature Darwin control requires its own artifact.
- The exact `195ae694` ordinary packaged artifact is Linux arm64.
  Its historical Selected C117 control passed. The prior project's
  Static receipt recorded 72 tests and zero skips. Its prospective
  authority check retained 56 inherited denials and zero new occurrences.
  See [the owner handoff](@thread:thr_5c2ngegjef#msg=56326).
- The source-check commands did not activate Selected. The private
  process cases, when qualified, cover standalone operation. Keep P26
  and P27 of the inventory open.

## Reproduction records and Draft custody

The private files below are under the pilot thread's storage. SHA-256
digests identify the retained contents.

| File | SHA-256 |
| --- | --- |
| `preflight.log` | `4c62ee27474eef85026c4723576f92fb542edf68258245a1e1d32d00b0ae9897` |
| `isolation-comparison.log` | `200a7e527c7598cddbec7658f7c9e7df16ff195425212540f2b33fb6017eedb4` |
| `isolation-warm.log` | `984ca2d81462664af7ec7b013cc100b112b425340e4f12ad2cc1bdbffedfb0c4` |
| `c112-scoped.log` | `6cca3ebf855ca16822059e439927552113b328ab77ae6ff98f64c2b6f7e2d812` |
| `c115-isolation-pilot.py` | `1016426ea70d61222980d91b1383bf103e2de891548169356c91be34c7b3ce20` |

The host MCP returned `invalid_project_root`. The local Draft create
returned `internal_failure: operation failure`. The repository Draft
workflow used AN1's provisional AN-T-4258. The pre-create check covered
versioned and unversioned filenames across ten checkout roots.
The seal check found this carrier alone across the same ten roots.
