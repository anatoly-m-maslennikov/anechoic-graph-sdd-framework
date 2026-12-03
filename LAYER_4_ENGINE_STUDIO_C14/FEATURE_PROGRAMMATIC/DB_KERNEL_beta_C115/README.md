# DB Kernel Beta standalone fixtures

DB Kernel Beta is an isolated process. Its own tests are its only callers in
this scope. It imports no other Component and makes no calls to one. It is not
selected by the running product. Its Draft specifies a future Runtime and
RO and RW server interfaces. The fixture launch supplies no Component
bindings. Use only disposable fixture databases.

The executable takes a database path, socket path, fixture instance ID,
private grant file, and DuckPGQ extension directory. An optional final
`--await-startup` flag enables staged startup. The grant file and socket
directory must be owned by the process user and deny group and other access.
The socket must not exist. Its private directory also holds the database.

For a scoped process, the grant file is JSON with an `instance_id` and a
`grants` list. Each entry has a Component ID in `component`, a distinct
token in `token`, and an `operations` list. The process checks the token
and `X-Anechoic-Component` against the Project and operation. C21 and C46
cannot receive a grant. Run with a Bookmark uses the `run_save` grant.
Standalone replay uses the explicit `--fixture-grant` flag before the
database path and the sealed fixture token file.

Build against DuckDB 2.0.0 with Rust 1.100.1. Set `DUCKDB_LIB_DIR` to a
compatible shared library and `CARGO_TARGET_DIR` to private build storage.
Run `cargo build --locked` and `cargo test --locked` with
`ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY` set. Set the platform dynamic-library
search path for the library. For the separate-process test, also set
`DB_KERNEL_BETA_BINARY`, then run `python3 -m unittest discover -s tests -v`.
The test uses only the Python standard library and C115-owned fixtures.

Run and Page support JSON, CSV, and scalar TOON delivery through the private
socket or as fixture-owned files. Page supports case-insensitive contains
filters, positional sort, and grouping. Run and Check validate UTF-16 caret
positions and support the trailing View directives in ordinary SQL.
The Result decoder handles scalar dates, times, timestamps, decimals, BLOBs,
large integers, lists, arrays, structs, and string-keyed maps.

Saved Runs, saved Views, query-log records, and Workspace documents use
fixture-local database storage. Private Workspaces bind to a session ID.
Views support optimistic revision updates, ordering, focus, duplication,
Run, Check, Fetch, and Save. Workspace documents keep SQL and revisions
across restart. The server keeps View results in memory, pins them while
owned by a View, and updates their IDs when a rebuild commits.
Result IDs are process-local. `C115_RESULT_TTL_SECONDS`
sets the Result lifetime and defaults to 3600. Pins retain Results across
expiry within one process. Startup removes only Result tables with a C115
ownership record in the fixture database.

Project Manifest and Model admission, production generation publication, and
release qualification remain outside standalone operation.

## Staged startup

Start with an owned prepared database containing an upload in
`ops.capture_uploads` and `stg.capture_parts`. With `--await-startup` the
private socket returns 503 for normal requests until the grant-authorized
`POST /database/startup-publication` commits its staged generation. The
upload provides a fixture-bound Manifest, the foreground or full Atom
capture, and optional Realization facts. It can initialize its supported
schema and register DuckPGQ before admitting reads. The cold path preserves
the deferred Archive directories for a later Atom publication.

The fixture grant can stage SQL before startup while normal reads and
Workbench operations wait for publication. Scoped runtime requests still
wait for startup. Fixture startup accepts the Current submission envelope
with an absent, null, or explicit Project selection. It checks a supplied
selection against the Project instance, Model staging root, and captured
Manifest reference and digest.

Startup accepts the Current C/P/S/T Status header and checks each
captured carrier against its family domain and Status group. The legacy
null header remains supported. The cold path still projects its supported
single-Component inputs and trusts the fixture's staged Model pin. It
preserves all three pin fields for later publication.
Earlier frozen databases provide a recorded Model content digest. The process
does not read model or carrier files. It admits
the fixed Atom and Relation shapes documented below. A retained C115
checkpoint requires a complete staged startup capture.

To replay the native startup wire, set `C115_CURRENT_STARTUP_SPECIMEN` to
the capture directory and `C115_CURRENT_STARTUP_SHA256` to the sealed digest
of its `sha256.txt`. Run `CurrentStartupWire` with the separate-process
tests. The directory must include the original submission, a submission
with the admitted selection, and the capture stream.

## Staged rebuild

The private fixture grant also authorizes `POST /database/rebuild-publication`.
Pass a generation UUID for an upload already staged in `ops.capture_uploads`
and `stg.capture_parts`. The process reads the upload, validates the fixture
identity and stored Model digest, and checks the Atom and Graph epochs in
the writer transaction. The initial epochs are 1 and 0 for a checkpoint
after standalone startup. A stale publication returns 409.

The route admits the supported `all`, Atom and Realization table targets,
`workbench_results`, and single retained Result selectors. A Result-only
rebuild uses a header with zero parts. Projection and Result replacement
commit together. Each replacement keeps its physical table and receives a
new query ID. A scoped rebuild follows affected Result dependencies.
Lifecycle reads and retained paging can continue while publication stages
its changes. Run admission waits for publication.

Full and addressed Realization captures can update imports, test edges,
source metadata, binding sidecars, traces, diagnostics, and generations.
The publisher requires source evidence for captured module paths. It
rejects omissions in incomplete coverage unless the capture explicitly
authorizes removal. A rejected producer capture can record attempted
diagnostics without advancing a generation.

A complete Atom capture supports simple Current and Archived SPEC carriers
with registered Component containment. Direct authored REFERENCES can
change within the admitted fixture graph. Duplicate carriers and their
diagnostics survive in staging without creating public Atom rows. A later
complete capture can resolve a collision and admit the surviving carrier.
The server keeps the captured Model and Project Manifest fixed and retires
Current's cached Atom frontier after projection changes.

Explicit rebuild requires a complete capture and refreshes affected Results.
The private `/database/atom-publication` route publishes a complete capture or
an addressed delta against the same Project, Model and Atom epoch. It validates
the Manifest witness, tracks foreground and Archive receipts, and completes
pending Archive directories when their scope matches. A newly discovered
duplicate can reject a previously admitted carrier outside the addressed
paths. A complete capture can resolve the rejection. Atom publication
preserves retained Result snapshots.

Addressed deltas can publish parse and read diagnostics, and re-admit a
rejected carrier supplied again as a candidate. An authored REFERENCES
target with a valid Atom reference can appear in Graph before its carrier
is admitted. Governing headers, arbitrary Relation declarations, and broader
parsed Atom shapes also remain open.

An Atom discovery failure records attempted evidence after rollback.

Uploads allow up to 32 nonempty parts of at most 64 KiB each.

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

Set `C115_ATOM_PACKET` and `C115_ATOM_PACKET_SHA256` to replay a sealed
publication packet. C115 copies the first checkpoint, verifies the original
staged bytes, and applies its four ordered requests to that disposable copy.
The test compares raw HTTP bodies and the ordered SQL evidence before and
after each request. For a packet with a prepared startup database, the
test starts in gated mode and replays startup first.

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

The ignored Rust test `scoped_rebuilds_retain_unaffected_ids_and_publish_owned_facts`
uses the frozen database and staged upload. It checks scoped Graph, Result,
and Atom publication, View Result replacement, incomplete coverage, binding
and trace evidence, rejected producer receipts, and Atom addition and removal.
The test verifies affected IDs, unaffected paging, late rollback and readback.
The subprocess Workspace test exercises revision races and restart.

The ignored Rust test `archive_duplicates_and_authored_references_commit_on_owned_copies`
checks complete Archive publication and rollback, direct REFERENCES through
DuckPGQ, duplicate staging and recovery, and a pending Archive delta completion.

Set `C115_HISTORICAL_PROJECTION_CONTROL` to the retained `row-parity-706211c8f0`
directory to run the historical projection comparison. The subprocess test
verifies the digests of both databases and their WAL files, recovers private
copies, and compares the previously recorded SQL counts and revision rows.

Set `C115_TIMING=1` with the frozen database and SQL variables to collect five
sequential samples on fresh copies. Each sample records two client reads and
Run, Page, and Check envelopes with per-request wall times. Startup measures
the subprocess to socket readiness. These samples do not establish full-path
performance or permit direct startup comparison with a different launcher.
