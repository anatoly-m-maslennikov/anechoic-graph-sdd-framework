# Programmatic Beta Runtime Spec

Use the new Rust DB Kernel and the two Beta Atom Lifecycle Tools through
the existing Project launch, Backend HTTP, MCP, and IWE Console. Reuse
the current watcher, capture, parsers, and Processor rules. Reuse
the existing owner processes where they fit. When Components share a
process, account for that scope once using the global RAM, disk, and
CPU settings.

The [Endpoint admission](programmatic-beta-endpoints/EndpointAdmission.lean) admits
53 of the 85 Draft Endpoint declarations. It keeps both lifecycle
Tools and the full source pipeline. Keep the other 32 declarations
in Draft for later Beta work.

## Storage

C115 provides three data operations through one DB Adapter.

| Operation | Contract |
| --- | --- |
| Create Database | Create a database at the requested path. Refuse if it exists. |
| Open Database | Open the database at the requested path and return an RO or RW handle. |
| Execute SQL | Run a query on RO or an ordered SQL transaction on RW. Report results or one explicit error. A missing commit reply has unknown effect. |

Both RO and RW are required. RW supports Loader staging, Processor
schema and derived tables, and IWE SQL Bookmarks.
Every database served by C115 is accessible through the DB Adapter
from any Project context. DuckDB enforces the opened handle's mode
and its external-access settings. Drop Project-specific DB grants,
per-table permission lists, and SQL inspection used to enforce them.
Use the transaction path for RW, including a single statement.

Reuse C115's Rust DuckDB integration, private transport, and owned
database creation. The inspected candidate opens Project data RO
and uses a separate in-memory DB for retained Results. Reuse the SQL
execution path and support RW opens against the selected database. Move
application Result identity and lifetime into IWE Console Services.
Demonstrate a writer commit visible to an admitted read through the
same server. Loader and Processor SQL goes through DB Adapter RW.
Reuse Python rules behind that write boundary. A read-only copy beside
a separate Project writer is not the storage path.

C115 stores data and executes SQL, including DDL and DuckDB
transactions. Source, Model, Structure, projection, rebuild, and
Workspace commands are outside the data API. Engine Runtime uses a
separate private health probe for DB Server readiness.

## Startup and supervision

Each process has a startup Endpoint. Its Solution names the launcher
or caller, what starts the work, and how readiness or completion is
reported. The Solution's `process_lifetime` property distinguishes
long-lived services from short-lived workers.

Engine Runtime, DB Server, the shared watcher, API Backend, and MCP
are long-lived. The watcher keeps the Loader subscriptions active.
A Loader pass, Processor job, or Tool invocation is short-lived.
An existing host can run any of these invocations in process.

Engine Runtime is the startup entry point. It reads global settings and
the enabled Project Manifest identities before starting and probing the
DB Server. After opening the databases and preparing each Project basis,
Runtime starts one watcher per Project. It calls C203 `start_loaders`
with the Project folder, ANECHOIC folder, and Project prefix. Stage 1
starts the ANECHOIC Loader on that watcher. After C217 confirms each
enabled Project's initial projection, Runtime starts and probes Backend,
then MCP. Backend uses `GET /health`.
The DB Server and MCP expose private `health` Endpoints to Engine Runtime.
These probes report service readiness without Project input.

Engine Runtime starts a replacement when an owned service exits
unexpectedly. A health check failure reports unavailability. A
requested stop ends supervision. A requested Project stop calls C203 `stop_loaders` for the admitted folder
before stopping the owned watcher and releasing the Project binding.
A missing reply after a dispatched
write leaves its outcome unknown. A later attempt requires a
separate request.

## Pipeline

At startup, Engine Runtime reads `enabled_projects` from global
settings through File Adapter RO. It uses the same adapter to read only the
Project Manifest Identity at each listed root. The same selection
supplies the direct control-folder name from the Manifest location and the
prefix from its Identity. Runtime checks both before starting the watcher.
Changes to the enabled list take effect on restart.

For each enabled Project, Runtime checks the database path through
File Adapter RO. Open an existing database at that path. For an absent
database, Create at that path and then Open after creation succeeds.
All enabled Project databases must open successfully before the bootstrap
Model is published. Return one explicit error on failure.

Reuse the serving owner and one Rust watcher per Project. Engine
Runtime can use DB Adapter RO and RW. Processors open their own RW
handle to the same database.
Database Maintenance installs the [Project database catalog](programmatic-beta-endpoints/ProjectDataCatalog.lean)
from the owning Components' Table DDL and the Atom Processor's hash view
declaration. Startup checks the exact catalog and reads the committed
Model and Structure basis. If the Model is absent, Project Model publishes
the shipped Canonical Model and Templates through DB Adapter RW.
When the basis is available, Engine Runtime starts the shared watchers.
C203 starts C211, which attaches under its own identity and begins the
foreground load. Runtime waits for the staging commit separately.

After a Loader commits the initial foreground STG batch, Engine Runtime
calls Atom and Relation Projection. Projection returns the receipt for
the first queryable Atoms after committing them. Engine Runtime records
it as Project readiness. Backend reads that state via `project_readiness`.

- **ANECHOIC Loader** captures carrier formats without applying the Project
  Model. It writes `stg_atoms` with `filename`, `filepath`, `header` (JSON),
  and `content` (JSON). It writes format issues and load attempts to its
  own ops tables. A load attempt starts at `started` and settles as
  `done` or `failed` when the outcome is known.
- **Atom Processor** validates against the applicable Model and publishes
  one `mrt_atoms` row per revision, with relations and derived fields.
- **Canon Processor** runs Model, Structure, and Formal Spec in dependency
  order as needed. The main Model Endpoint is `build_model` and any
  Component may call it. Structure publishes `mrt_project`,
  `mrt_components`, and `mrt_endpoints`. Formal Spec publishes
  `mrt_formal_spec`. Derive the To-Be graph from that output when
  conformance is introduced.
- **Implementation Loader** starts after the applicable Model, Structure,
  and Formal Spec are available. It stages source and extracts import and
  call facts using that basis. It owns its own parse issues.
- **Realization Processor** uses the implementation staging rows to
  publish the As-Is graph in `mrt_realization`. Retain source coordinates
  and unresolved sites. Spec-Code conformance is deferred.

Each owner writes its own tables. Canon uses one applied table, one
attempt table, and one compile-issue table across its builders. Each
successful build publishes its data and Last handled hashes together.

Engine Runtime first waits for the bootstrap Atom projection. Then it
reads the `mrt_current_hashes` SQL view and `ops_canon_applied`.
Runtime queues one pending trigger per Project and changed builder.
Model Manifest and Template changes trigger Model. Component and Endpoint
Identity changes trigger Structure. Boundaries, Contracts, and Solution
changes trigger Formal Spec. The Project Manifest comes from files.

Within each Project, both use one row per Atom ID and formal section
with `atom_id`, `section`, `hash`, `atom_version`, and `updated_at`.
SQL sets `updated_at` when it writes the row. Last handled records the
version and hash the builder actually used. A successful build removes
Last handled rows for sections that no longer exist.

Engine Runtime runs one DuckDB query that compares Current and Last
handled by Atom ID and section. DuckDB returns the distinct affected
builder kinds for added, changed, and removed hashes. Runtime queues
those kinds for the admitted Project. A version or timestamp change with
the same hash leaves the queue as it is. The in-memory queue holds one
pending trigger per Project and builder. Updates to several manifests
share that trigger. An update during a build can queue one follow-up.

C211 continues committing STG while a Canon chain runs. C201 defers normal
STG-to-MRT publication until the chain settles. If Model and Templates change,
C217 refreshes the chain's retained staging generation before Structure.
Once the chain settles, C201 projects the newest unpublished STG generation
once. If several commits were coalesced, C217 reconciles from that snapshot.
C201 discovers new formal work from the resulting MRT publication.

A trigger identifies the Project and builder. The builder reads all
its active manifests and relevant formal sections from the DB, builds
and checks the output, then publishes it. The trigger carries no
manifest selector or snapshot.

A failed invocation returns one explicit error. A new attempt requires
a separate request or changed inputs. If startup can rediscover old
work, the builder uses the latest started input key for its complete
input set to suppress replay.

Replace the old capture-to-Kernel upload with Loader-owned STG SQL.
Preserve scope, parse-issue separation, generation identity and coverage.
Each Loader makes an independent commit from its watcher subscription.

The first build can host Loader and Processor bindings in existing
owner processes. Connect those bindings through the DB Adapter.
A new process layout or parser rewrite requires
its own justification.

## Tools and clients

Bind the Backend Tool registry to Create Update Atom and Change Atom
Status. Reuse the Tool code, exact revision checks, and guarded
file plans. The File Adapter confirms changes by read-back. On the
first failure, stop and return one error with the changes already
confirmed. Watcher-triggered publication has its own outcome.

Reuse the Tool's bounded basis reads. The existing C111 code obtains
the admitted lifecycle generation and the exact carrier location.
Execute those two named operations as the existing parameterized
Python SQL through DB Adapter RO. Keep generation pins. The File
Adapter supplies current file contents and edits.

Retain Backend HTTP, MCP tools/list and tools/call, and the standalone
IWE Console. The packaged OpenAPI describes the admitted Backend
surface. MCP advertises and dispatches only the two Atom Lifecycle
Tools, SQL Run, and SQL Page.
Workspace and View operations remain on the Backend for the Console.
Open tabs, the selected tab, and unsaved SQL are session-local. The Console
persists named SQL as Bookmarks in `iwe.bookmarks`. Project IWE Settings are deferred. Console and MCP share native DuckDB query logging.
CodexHook supplies Project folder and session.

The IWE Console uses one SQL editor in the default View for the
admitted session. IWE Console Services owns Run, Page, and Result
lifetime. DuckDB validates SQL during execution. Run returns query
errors through the typed error contract. Console SQL uses RO.
Run, Page, and View Fetch return inline JSON matrices in bounded pages. Omitted delivery arguments select inline
JSON. Page and View Fetch retain Grid sorting, filtering, and grouping.

An admitted View Run clears the old Result first. Watcher-driven
publication leaves retained Results on their original snapshot.
An operator can Run again to query the latest published data.

## Excluded operations

- Retire Kernel capture uploads, domain publication, basis/seal/commit
  calls, and Rust lifecycle-catalog routes when the scoped SQL paths
  replace them.
- Retire the Kernel's private Run, Page and Result management routes
  once IWE Console Services owns those effects through SQL. Use the
  Endpoint admission rules for the Beta operation variants, Backend dispatch,
  MCP catalog, Console actions and packaged OpenAPI.
- Exclude query_template, legacy Atom lifecycle aliases, browser Codex
  session launch, embedded MCP App resources, and the Console graph
  snapshot CLI. Keep standalone Console and internal capture helpers.
- Exclude release commands from the framework API. The Project CLI
  remains the entry point.
- Defer the IWE Console and Engine Runtime manual data rebuild
  endpoints and automatic replacement of retained Results.
  Page still accepts Result IDs.
- Defer standalone SQL Check and View Check. The Console sends SQL
  directly to Run.
- Remove the separate Runtime activation operation. The Processors
  publish their own results.
- Remove application retries, fallback, request replay after restart, and the full
  recovery journal. Use DuckDB transactions for native DB rollback.
  Remove application undo and rollback demonstrations from acceptance.
- Defer file delivery, automatic delivery selection, CSV, and TOON.
  Keep the separate packaged OpenAPI export.
- Defer the graphical explorer. Publish both graphs in the pipeline
  and keep the Realization Graph and To-Be graph queryable through SQL.
- Build the Project Model in the Runtime pipeline. Exclude the separate
  offline Project Model workflow. Keep the installed bootstrap Model.

The [source references](SOURCE-REFERENCES.md) pin existing callers.
Current canaries use template lookup and release-command Tools. Bind
those checks to admitted SQL or the Project CLI before retiring the
compatibility surface in Beta. The graph build entry also has internal
consumers. Keep its parser and capture helpers.

Defer saved SQL and run-and-save, query history, Workspace
and View listing, View creation and tab management, schema-backed
autocomplete, Atom document browsing, the separate metadata discovery
operation, Component rename, Spec Bind editing and comparison, and
separate audit publication. Keep parse issues, trace diagnostics, the
As-Is and To-Be graphs, and existing Spec Bind data. Route the Beta
/status entry to the canonical IWE Console status operation. Use the
packaged scoped registry for the active Backend and MCP catalog.

## Error responses

The [error contract](ERROR-CONTRACT.md) applies to every Endpoint and
Solution. Verify status 400 with invalid_input and status 500 with
internal_error and a trace ID. Use both real imported API calls and
service calls. HTTP mirrors the typed status and MCP preserves the
same fields in its Tool error.

## Build and acceptance

1. Start Engine Runtime with a fresh disposable Project in
   `enabled_projects` and explicit Beta selection. Verify its Manifest
   and the DB Server, Backend, and MCP health responses. Observe
   replacement after an owned child exits unexpectedly and confirm a
   previously dispatched request is not replayed.
2. Enable two Projects. Observe Open for an existing database and Create
   followed by Open at the same path for an absent database. Verify both
   Opens succeed before either bootstrap Model is published. Commit an
   STG batch over RW and read the same rows over RO. Refuse a write over RO.
3. After schema installation and bootstrap Model publication, start the
   watchers and ANECHOIC Loaders. Verify that Backend admits the Project
   after reading Engine Runtime readiness based on the committed Atom
   and Relation Projection receipt.
   Verify the three formal triggers. Compare a changed hash and an
   unchanged hash on a new Atom version. Change two manifests for one
   builder and confirm a single pending trigger and a build from its
   complete manifest set. Verify its Last handled rows update on commit.
   Observe the Implementation Loader on the same watcher. Query the
   Realization Graph for an import and a call with source locations.
4. Call both Beta Tools through the normal Backend and MCP. Verify
   files, then observe the watcher-driven DB update separately. Verify
   SQL Run and Page in the Console, including Grid sorting, filtering,
   and grouping. Run invalid SQL and verify the DuckDB error reaches
   the caller. Observe a View Run failure after clear. Verify that
   an ordinary publication preserves the
   prior Result snapshot and that a separate Run reads the new data.
5. Match packaged OpenAPI to the Backend profile and verify MCP
   advertises only its four tools. Refuse Workspace and View commands
   through MCP and verify them through the Console's HTTP route.
   Verify the default SQL editor sends no standalone Check, saved SQL,
   history, manual rebuild, or graphical explorer requests.
   Check inline JSON paging and refuse deferred delivery options.
   Use a Beta canary for the retained routes and keep Current checks
   on the Current profile. Refuse deferred operations before dispatch.
   Verify one explicit error per failed invocation. On a partial
   file failure, check the returned changes against confirmed writes.
   If startup schedules automatically, check that it skips a previously
   started invocation with the same inputs.

The [Lean call checks](programmatic-beta-endpoints/ComponentWiring.lean)
verify the declared edges. The [SQL checks](programmatic-beta-endpoints/StorageSqlChecks.lean)
verify the three operations and distinguish read and transaction
outcomes. The [execution checks](programmatic-beta-endpoints/PipelineExecutionChecks.lean)
verify RO/RW, schema success, formal hash comparison, trigger
coalescing, restart suppression, and partial file failure. Actual process, SQL, and file evidence belongs to the runtime build.
