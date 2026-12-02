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

The Result registry is process-local. An interrupted process can leave
orphaned Result tables in the disposable database. Project Manifest and Model
admission, production generation publication, and release qualification are
outside this standalone scope.

## Staged rebuild

The private fixture grant also authorizes `POST /database/rebuild-publication`.
Pass a generation UUID for an upload already staged in `ops.capture_uploads`
and `stg.capture_parts`. The process reads the upload, validates the fixture
identity and stored Model digest, and checks the Atom and Graph epochs in
the writer transaction. The initial epochs are 1 and 0 for a checkpoint
after standalone startup. A stale publication returns 409.

The supported scope is `all` on a checkpoint with unchanged Atom carriers
and a complete Realization capture of import facts. The server applies
the Graph rows and source metadata, updates the generation rows, and
re-executes retained Results in creation order. Each replacement keeps its
physical table and receives a new query ID. Paging can read the previous
committed Result until publication commits. A failed refresh rolls back
the projections, generations, and replacement tables together.

The fixture scope excludes changed Atom carriers, partial capture, failed
source reads, and changes to test edges, binding sidecars, and native trace
facts. It uses the checkpoint's existing DuckPGQ registration. Run admission
waits during staged rebuild; lifecycle reads and retained paging can continue.
Uploads allow at most 32 nonempty parts of at most 64 KiB each.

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
The replay compares each status and response. It maps generated query IDs by
the operation that issued them and verifies the replacement IDs by that same
mapping. Set `C115_REBUILD_ARTIFACT` and its manifest, stream, and submission
SHA-256 variables to stage a path-rebound copy of the captured upload. Each
replay records subprocess startup, staging, and request wall times.

The ignored Rust test `frozen_rebuild_publishes_graph_and_results_atomically`
uses the staged upload and copies of the frozen database and the rebuilt
Current database (`C115_CURRENT_REBUILT_DB`). Verify their SHA-256 hashes
before and after the test. It tests late rollback, two readers during
publication, retained paging, Graph traversal, durable generations, and
stale retry after reopening. It compares projection rows against Current.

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
