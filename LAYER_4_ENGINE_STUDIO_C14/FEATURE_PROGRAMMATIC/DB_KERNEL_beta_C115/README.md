# DB Kernel Beta standalone checkpoint

DB Kernel Beta is an isolated process. Its own tests are its only callers in
this scope. It imports no other Component and makes no calls to one. It is not
selected by the running product. It has no admitted Model Runtime or server
interface. Use only disposable fixture databases.

The executable takes five positional arguments: database path, socket path,
fixture instance ID, private grant file, and DuckPGQ extension directory. The
grant file and socket directory must be owned by the process user and deny
group and other access. The socket must not exist. The database must be a
direct child of the private socket directory.

Build against DuckDB 2.0.0 with Rust 1.100.1. Set `DUCKDB_LIB_DIR` to a
compatible shared library and `CARGO_TARGET_DIR` to private build storage.
Run `cargo build --locked` and `cargo test --locked` with
`ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY` set. Set the platform dynamic-library
search path for the library. For the separate-process test, also set
`DB_KERNEL_BETA_BINARY`, then run `python3 -m unittest discover -s tests -v`.
The test uses only the Python standard library and C115-owned fixtures.

The process supports basic SQL values and typed list and struct parameters
when DuckDB provides their expected types. Other types return errors. Inline
Run and Page support JSON matrix and TOON delivery. Check supports a single
SELECT without cursor selection. Grid, cursor selection,
saved Runs, file delivery, and CSV delivery return errors. Results become eligible for cleanup after one hour when Run or Page is
called. Configurable TTL and View pins are not implemented.

This checkpoint does not establish Project Manifest or Model admission,
production generation publication, full Result refresh, Graph parity, or
release qualification. The Result registry is process-local. Cleanup of orphaned
Result tables after an interrupted process is not implemented.

The private socket and grant file restrict access by operating-system user.
They do not attest that a same-user caller is an owned test. The zero-client
claim is a declared Model boundary and a source audit, not a same-user sandbox.

For an offline comparison, provide a quiescent DuckDB file with no `.wal`, its
SHA-256 in `C115_FROZEN_DB_SHA256`, its path in `C115_FROZEN_DB`, and the
comparison SELECT in `C115_FROZEN_SQL`. Run the standard-library tests above.
The owned probe verifies the source and disposable copy before startup and the
source again after shutdown. It records startup, two Run/Page envelopes, Check, and
wall times as JSON. A single sample and concurrent client starts do not prove
server overlap or a performance difference. This probe alone does not prove
Project admission, refresh, rollback, full Workbench parity, or full-path
profiling.

Set `C115_CURRENT_WIRE` and `C115_CURRENT_WIRE_SHA256` with the frozen database
variables to replay a captured Current wire sequence against a separate copy.
The replay reports every response and fails if any differ after query-ID
normalization. Optional `C115_REBUILD_ARTIFACT` and its manifest, stream, and
submission SHA-256 variables stage a path-rebound copy of the captured upload.
Connection-local catalog parity is not established. A failed comparison is a
parity gap, not a passing qualification.

The ignored Rust test `frozen_project_independent_readers_during_commit_and_rollback`
uses a disposable copy of `C115_FROZEN_DB`. Verify that file's SHA-256 before
and after the test. It pauses an uncommitted write and requires two reserved
readers over the owned UDS to return the previous rows. Two Run/Page requests
also return that basis while the writer is paused. It then checks commit and
rollback. The UDS server is in the test process; the probe is not a normal
launcher or public-gateway test.

Set `C115_TIMING=1` with the frozen database and SQL variables to collect five
sequential samples on fresh copies. Each sample records two client reads and
Run, Page, and Check envelopes with per-request wall times. Startup measures
the subprocess to socket readiness. These samples do not establish full-path
performance or permit direct startup comparison with a different launcher.
