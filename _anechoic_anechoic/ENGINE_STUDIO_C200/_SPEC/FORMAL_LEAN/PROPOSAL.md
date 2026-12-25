# Engine Studio Component structure

**Status** Consolidated Draft proposal under AN-T-4215. [Decision record](../programmatic-beta-consolidated-review/DECISIONS.md)

## Structure

- Engine Runtime
- DB Server
- Source Loaders
  - ANECHOIC Loader
  - Implementation Loader
- Processors
  - Project Model
  - Project Structure
  - Architecture
  - Implementation Analysis
  - Atom and relation projections, audits, and observations
- Tools
  - Atom Lifecycle
  - Component Lifecycle
  - Spec Bind Lifecycle
- API Backend
  - IWE Console Services
- MCP
- IWE Console

Shared libraries are one DB Adapter and one File Adapter. Each exposes
explicit RO and RW entry points. The structure assigns responsibilities
independently of process placement.

## Purpose and allowed responsibilities

| Component | Purpose | Allowlist |
| --- | --- | --- |
| Engine Runtime | Start and coordinate the system. | Read global runtime settings. Read the Project Manifest Identity at each root listed in `enabled_projects`. Resolve Project identity, configuration, and access. Start and supervise services. Check DB triggers, own the in-memory Processor work queues, and dispatch queued invocations. |
| DB Server | Execute SQL. | Create and open admitted databases. Execute SQL. Return results or database errors. |
| Source Loaders | Keep STG current with Project files. | Consume the Engine Runtime’s one watcher for the Project. Find, read, capture, and parse source. Commit each Loader's STG data independently. Record parse failures in `ingestions_issues`. |
| Processors | Produce and maintain derived Project data. | Read DB inputs and write owned MRT, BIZ, and OPS outputs. Own SQL views, materialized refreshes, schema installation and migrations, staging cleanup, and retention. |
| Tools | Perform and confirm requested file edits. | Receive lifecycle requests from authorized callers. Read and validate the requested files through the File Adapter. Create, edit, or move them. Read back the affected paths to confirm the effects and return the file outcome. Atom Lifecycle may read its exact lifecycle basis through DB Adapter RO. |
| API Backend | Provide the HTTP API for Project data and operations. | Authenticate callers, resolve Project scope, serve the Tool catalog, read authorized published data, and route requests to their owners. Return results and errors. Export the packaged OpenAPI document from the Tool registry and Framework Version. |
| MCP | Make selected API operations available as agent tools. | Describe exposed tools, call the API Backend, and return its results. |
| IWE Console | Provide the standalone browser workspace. | Display Project data and submit user actions through the API Backend. |

The API returns the Tool outcome after file read-back. Tool edits
follow the ordinary shared watcher path through Loader staging and
Processor indexing. Indexing has its own outcome.

## DB Server and Source Loaders

The DB Server exposes Create Database, Open Database, and Execute SQL.
Execute SQL accepts a read or an admitted atomic SQL batch. SQL
transactions remain DB operations.

Source Loaders own the capture, parse, and source staging work removed
from the DB Server. Engine Runtime owns the watcher and startup.
Processors validate staged inputs and publish derived data. API
Backend owns IWE Console Services behavior.

## Source Loaders

| Component | Purpose | Allowlist |
| --- | --- | --- |
| ANECHOIC Loader | Stage ANECHOIC source independently of the Project schema. | Watch, capture, parse source formats, and load Atoms, Manifests, Templates, and other ANECHOIC source into STG. Record parse failures. |
| Implementation Loader | Stage implementation source with schema-aware parsing. | Watch and capture actual source code. Apply the relevant implementation schema when parsing and staging the code. Record parse failures. |

One admitted serving Runtime owns the Project watcher. Each Loader
consumes changes for its paths and commits its own staging generation.
For a move across subscriptions, the source Loader sees a removal and
the destination Loader sees a creation under the same watcher observation.
A Processor pins the committed generations it reads.

When an owned formal input changes during a Processor invocation,
Engine Runtime queues separate work on the new basis. The running
invocation continues with its pinned generations. A staging generation
alone does not make an unchanged formal input eligible for a new build.

Each staged formal declaration exposes separate columns for Identity,
Boundaries, Contract, Solution, and Formal Claim. A Processor-owned
SQL projection reads the columns and computes each hash in the DB.
Include Formal Claims defined by Model Manifest templates. Ignore
standalone Formal Claims elsewhere. Ignored Claims produce no hash or
work and retain any prior Last applied row. Prose edits leave the formal
hashes unchanged.

The DB keeps two tables with one row per Atom ID and formal section
within the Project. Each row has `atom_id`, `section`, `hash`, and
`updated_at`. Each insert sets `updated_at` to SQL `now()`.

- **Current** records section hashes from staged Active Manifests and Solution Atoms.
- **Last applied** records the section hash used in a successful build.

Engine Runtime matches rows by Atom ID and section and compares hashes
to find pending work. A recorded failure for the same input basis stays
settled across restart. On a successful build, the Processor commits the
output and the Last applied rows for the exact formal inputs it owns
and used.

When a valid revision confirms removal of a tracked formal section, Engine Runtime queues a
rebuild without that section. On success, the Processor commits the new
output and removes the section's Last applied row in the same
transaction.

## Processors

| Component | Purpose | Allowlist |
| --- | --- | --- |
| Project Model | Publish the Project Model and its Templates. | Read Model Manifests for entities, relations, and Occurrents, and Template definitions, from the DB. Validate them, resolve the Templates, compile the Model, and publish the Model and resolved Templates together. |
| Project Structure | Publish Component and Component Seed identities. | Read the Identity parts of Component Manifests and Component Seed declarations from the DB. Validate and publish ID, parent ID, name, layer, and other applicable identity fields. |
| Architecture | Publish the Project's formal architecture and to-be graph. | Read Manifest Boundaries and API Contracts, and the Solution section of Solution Atoms, from the DB. Use the Formal Spec Engine to validate those declarations and their relationships. Publish declarations, the to-be graph, and validation results. |
| Implementation Analysis | Publish the as-is graph and findings. | Read staged code and committed Model, Structure, and Architecture. Build the as-is graph, including imports and calls. Compare it with the to-be graph through Spec Bind connections. Publish access findings, including unresolved sites. |
| Atom and relation projections, audits, and observations | Publish queryable Project data and findings. | Read admitted inputs from the DB and update the owned projections, audits, and observations. |

Project Structure owns Component and Component Seed Identity parts.
Project Model owns Model Manifests and resolves Project Templates.
Architecture owns Manifest Boundaries and API Contracts and the Solution
section of Solution Atoms. Each Processor updates Last applied for the
formal inputs it owns and used.

Use Spec Bind connections to relate implementation to formal Spec.
On a change, rebuild the affected graph records, connections, and
checks. Reuse outputs whose inputs stay the same.

Processors own the schema and lifecycle of ingestion-issue tables,
including migration from Current tables. Each Loader records parse
failures in its assigned table. Processors record their own validation
and generation failures. If a required input is unreadable, the
Processor returns one explicit error and publishes no new output.

The Processor that builds an output owns its validation. Build the
output, check it for errors, translate it into tables, then load the
tables into the DB. This includes the Project Manifest tables that
Engine Runtime hot-reloads.

A reader that cannot use the published tables fails its invocation with
one explicit error.

Every failed invocation ends with one explicit error. Further work
requires a separately initiated invocation. A new input is a separate
trigger. Processor failure records carry the input basis so Engine
Runtime can distinguish settled failures from pending work on restart.

## IWE Console Services

IWE Console is the product. IWE Console Services is the API Backend subcomponent that serves it. It owns Workspace state,
saved Views, and the retained Result lifecycle. It serves Run, Page,
and Check for the admitted Project through the DB Adapter. Processors
publish the underlying queryable data. An ordinary source refresh
keeps each retained Result tied to its original Run. Page reads that
snapshot. A new Run uses the latest published data.

An admitted View Run clears that View's previous Result before executing
the new query. If the query fails, the View stays clear and the Run returns
one error. A rejected request leaves the View as it was.

An explicit rebuild requires one registered named data target.
Engine Runtime resolves it and dispatches its Processor work. IWE Console Services
refuses `all`, wildcards, `workbench_results`, and individual Result
rebuild selectors before dispatch. Result IDs remain valid for Page.

The data commits before IWE Console Services refreshes affected retained Results. Each successful
replacement updates the Views that reference it. If a Result refresh
fails, IWE Console Services returns one explicit error. The rebuilt data stays
committed and the failed Result and its View links remain available.

## Epic promotion

The caller supplies the exact Epic revision. Atom Lifecycle Tools read
the Project files through the File Adapter and discover the predecessors
and their companion trees. The Tool plans every required file change and
checks all destinations before the first write. Incomplete discovery or
an invalid destination produces one explicit error before any file changes.

## Shared adapter boundaries

| Library | Purpose | RO allowlist | RW allowlist |
| --- | --- | --- | --- |
| DB Adapter | Provide the DB Server client interface. | Execute scoped read queries. | Execute scoped read queries and SQL writes, including authorized transactions. |
| File Adapter | Provide Project file access. | Find and read paths in scope. | Find, read, create, edit, and move paths in scope. |

Every external DB client uses the DB Adapter. Both RO and RW handles use the same admitted Project database. Components access Project
files through the File Adapter. The selected mode and the caller's
admitted scope both apply to each operation.

## Solution direction

Each Framework Version ships a compiled default bootstrap Model.
Engine Runtime reads `enabled_projects` from global settings at
startup. It starts and checks the DB Server, Backend, and MCP in that
order. For each listed root, Runtime reads Project Manifest Identity
and loads the default Model shipped with its installed Framework
Version. It invokes Processor schema setup and starts the ANECHOIC
Loader. The API reports ready when the first usable
bootstrap generation commits with foreground Atoms. The ANECHOIC
Loader loads Archived Atoms in the background.

The ANECHOIC Loader stages the formal inputs. Engine Runtime runs the
formal build in order: Project Model, Project Structure, then
Architecture. Each stage uses the compatible committed outputs it
requires. Engine Runtime starts the Implementation Loader
only after a valid Project Model and its compatible Structure and
Architecture commit. If the first Project Model fails, keep the
Implementation Loader stopped.

Project Model validates the candidate Model. Activate it only with
compatible Structure and Architecture. On candidate failure, report the
failure and keep the Model already in use. On a fresh Project, that is
the default bootstrap Model.

Atom processing continues against the active Model during a formal
build. After activation of the new Model, Structure, and Architecture,
Engine Runtime can queue Atom processing on the new basis.

Engine Runtime hot-reloads committed Project Manifest tables while
the Project runs. At activation, compare the staged build's declared
input hashes with the current values for those inputs. Activate the
staged build when they match. A Manifest change outside those inputs
requires no formal rebuild or revalidation.

If a declared input changes, keep serving the active basis and apply
the existing scheduling rules to the changed input. The bootstrap
readiness receipt stays bound to its startup Manifest. Global Runtime
settings, including the enabled Project list, take effect on restart.

Global Runtime settings supply RAM, disk, and CPU limits. The admitted
startup snapshot fixes those limits for the Runtime. The observer must
supply measurements for its admitted scope.

Both Loaders run continuously once started. Processors and Tools run
on demand. Compile Project Models in the Runtime pipeline.

Python is the default for engine implementation. The DB Server and
both Source Loaders use Rust. Reuse the old Python Kernel's transformation
logic in Processors. Put suitable transformations in SQL views and have
Processors refresh persisted outputs when needed.

MCP and IWE Console use the API Backend over HTTP. CodexHook supplies
the Project folder and session ID with each request to MCP.

During adoption, retire browser-launched Codex sessions, the MCP App
resource that embeds IWE Console, and the Console's standalone graph
snapshot CLI surface. Implementation Loader stages the source inputs
for Implementation Analysis. IWE Console queries the published graph through API Backend.

Studio retires `query_template` from the public catalog, dispatch, and packaged OpenAPI.
Release commands stay in the Project CLI. The framework runtime excludes
`local_release_command` and `public_release_command`. The Backend, MCP,
and packaged OpenAPI share the admitted registry boundary.

Registration, exact grants, and migration from existing Component
boundaries belong to the adoption work. The allowlists describe the
proposed target.
