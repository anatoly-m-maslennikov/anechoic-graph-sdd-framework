# DB Kernel Beta

The server opens owner-selected DuckDB databases read-only and serves scoped
queries over private Unix sockets. An owner configuration can create a database
at an explicitly supplied path without replacing an existing file. It can serve
multiple independent databases in one process.

Each database has a private grant file and socket. C45 grants admit Check, Run,
Page, pin, unpin, and drop. C111 select grants admit the lifecycle catalog and
exact Atom-path read routes. The latter remain until their Python replacements
are connected. Publication and Project mutation routes are refused.

The server stores retained Results and query-local data in memory, separate from
the read-only Project database. Result IDs are process-local. Set
`C115_RESULT_TTL_SECONDS` to change their lifetime from the default one hour.

Use the pinned Rust toolchain in `rust-toolchain.toml` and DuckDB 2.0.0. Set
`DUCKDB_LIB_DIR` to the compatible shared library and `CARGO_TARGET_DIR` to
private build storage. Run `cargo check --locked` and focused `cargo test
--locked` checks. Native query tests also require the DuckPGQ extension.

The process control in `DB_KERNEL_C115__tests/test_multi_database.py` checks two databases in
one process. Set `C115_TEST_BINARY`, `C115_TEST_GENERATION`, and
`C115_TEST_EXTENSION_DIRECTORY` to the built binary and owned test assets.

## Studio DB Server (C202)

The same Rust binary has a separate, opt-in `--c202 /absolute/path/db.sock`
mode. Supply a fresh, owner-only socket directory and a process-scoped
`ANECHOIC_C202_RUNTIME_TOKEN` (at least 32 URL-safe characters). The owner
is responsible for stopping the process and removing its run directory.
The default C115 routes and launch arguments are unchanged.

The first C202 route is `POST /health` with body `{}`, component `C201`,
and the runtime bearer token. It reports `ready` and the stable
`server_instance` before any Project database is open. Without a grants file,
only health is served.
Run the health check against the linked binary. From the crate directory,
set `ENGINE_PROJECT` to the locked Engine project, and keep it for the other
examples below:

```sh
ENGINE_PROJECT="$(cd ../../.. && pwd -P)/LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
uv run --project "$ENGINE_PROJECT" --locked --no-compile-bytecode \
  --no-default-groups --group runtime \
  python -B DB_KERNEL_C115__tests/c202_health_process.py /path/to/anechoic-db-kernel
```

The experimental `c202-native-open` Cargo feature builds the existing-only
bridge beside the pinned DuckDB library. It is off by default. Set
`C202_DUCKDB_SOURCE_PACKAGE` to the locked
`libduckdb-sys` 1.20000.2 source directory containing `.duckdb-release` and
`duckdb.tar.gz`, and `DUCKDB_LIB_DIR` to the matching DuckDB v2.0.0 native
library. The bridge is only supported when built and linked against that
exact source pin. C202 does not accept a custom extension directory.

```sh
cargo build --locked --features c202-native-open
```

Studio's Docker build instead enables `duckdb-download` with
`DUCKDB_DOWNLOAD_LIB=1` and leaves `DUCKDB_LIB_DIR` unset. The same locked
`libduckdb-sys` crate downloads the target's shared library from its
`.duckdb-release` pin; Docker packages that exact library alongside the kernel.
The source package is still required for the C++ bridge. Normal host builds
keep `duckdb-download` off and use the explicit library directory above.

With `c202-native-open`, `--c202 /absolute/path/db.sock /absolute/path/grants.json`
enables `POST /create_database`, `POST /open_database`, and `POST /execute_query`.
The Runtime must
write the grants as an owner-only regular file in a private, canonical
directory. It supplies a fresh `server_instance` v4 UUID for each launch and
`create_database` and `open_database` arrays. Each entry has `caller` (`C209`),
`bearer`, `project`, `runtime`, `instance_id`, `database`, `storage_id`, `target`,
`operation`, `authority_ref`, `original_component` (canonical component ID),
and a pinned absolute `path`. Open grants also have `mode` (`RO` or `RW`).
C209 remains the authenticated transport peer. C202 matches the original
component in the request to the Runtime-issued grant and echoes it on open.
Callers send scope fields and an authority reference,
not a filesystem path. An optional `execute_query` array uses the same scope
fields and `mode`, omits `path`, and sets `open_authority_ref` to the matching
open grant, including the same original component. For a Runtime-owned internal
atomic batch, an allowed original component and operation must match as a pair;
only that execution grant may set `internal_batch: true`. Ordinary requests
cannot set it. A trusted Runtime must still issue the grant for the real caller.

RW is trusted local DuckDB admin: it can attach other local databases and use
resources accessible to the server process. RO runs one statement in a native
read-only transaction. Ordinary RW runs one statement and returns one result
slot and a matching commit receipt. Internal batches return ordered slots.
Confirmed write failures identify the invocation, connection, and transaction;
C209 reports an unknown outcome if that settlement evidence is incomplete.
C202 owns transaction control, and database rollback does not undo effects
outside the database. Keep the credentials and socket private.

For C202 and C209, each bound endpoint uses its exact formal name for its
package and entry function. The package sidecar `<endpoint>__spec_bind.yaml`
pins the exact Active declaration revision. The Stage 1 Lean verifier checks
this binding evidence separately from the real-process behavior check.

Run the disposable functional check through the real C209 Python adapter:

```sh
uv run --project "$ENGINE_PROJECT" --locked --no-compile-bytecode \
  --no-default-groups --group runtime \
  python -B DB_KERNEL_C115__tests/c202_c209_lifecycle_process.py /path/to/anechoic-db-kernel --sql
# DB acceptance: run this script from an isolated Git archive copy with the
# candidate spec and implementation overlaid and the DB binary built there.
# Set LEAN_PATH to the compiled Stage 1 dependencies first.
uv run --project "$ENGINE_PROJECT" --locked --no-compile-bytecode \
  --no-default-groups --group runtime \
  python -B DB_KERNEL_C115__tests/c202_c209_lifecycle_process.py /path/to/anechoic-db-kernel \
  --project-copy /path/to/copy --lean /path/to/lean
```

### Lean-generated settlement cases

DB acceptance always generates a fresh fixture from the spec in the copy. It
fails if Lean or case generation fails, or if any case fails in the real-process
suite. `--sql` alone is a smoke test, not DB acceptance.

For standalone runs, set `ANECHOIC_DB_SETTLEMENT_CASES` to an absolute JSON output path when running
`programmatic-endpoints/verify.sh`. It runs `C202SettlementCases.lean`
against the same checked DB spec and writes deterministic caller-visible
expectations. To emit the file without the rest of Stage 1, run
`lean --run C202SettlementCases.lean /absolute/path/settlement.json` with
`LEAN_PATH` set to the current compiled endpoint and C9 dependencies.

```sh
uv run --project "$ENGINE_PROJECT" --locked --no-compile-bytecode \
  --no-default-groups --group runtime \
  python -B DB_KERNEL_C115__tests/c202_c209_lifecycle_process.py /path/to/anechoic-db-kernel \
  --settlement-cases /absolute/path/settlement.json
```

The runner performs real rollbacks on a disposable database, then uses a local
relay to vary or drop the replies as the cases specify. It compares the adapter's
verdict and number of write submissions with the Lean output and reads back the
unchanged database. This covers transport behavior not proved by the translated
arity or receipt helpers; it does not synthesize native DuckDB failure modes.
