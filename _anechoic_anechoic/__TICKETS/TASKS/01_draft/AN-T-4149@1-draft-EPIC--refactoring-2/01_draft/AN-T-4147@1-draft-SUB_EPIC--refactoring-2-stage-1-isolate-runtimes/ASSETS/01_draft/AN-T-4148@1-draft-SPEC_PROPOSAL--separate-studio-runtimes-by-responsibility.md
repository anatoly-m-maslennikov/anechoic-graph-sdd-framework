---
atom_family: TKT
atom_id: AN-T-4148
container:
  atom: AN-T-4147
priority: 2
context:
  template: Spec Proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T10:55:42.334883+00:00'
---

## Summary

Separate Studio runtimes by responsibility

## Proposal

Give Studio separate runtimes for database execution, source capture,
Canon building, tools and the API Backend. Host the Orchestrator in
the API Backend Runtime initially. The Kernel is a passive DB Server.

Use the technical name with its recording-studio name on first use.
For example, use Atom Loader (Vocal Channel).

### Stage 1 scope

AN-T-4147 defines the existing Programmatic Components, their proposed
layer order, and the isolation gate. Start from that tree. Establish
independent Runtimes and remove cross-Runtime imports first. AN-T-4180
tracks the unfinished Model and Manifest migration, Rust Atom loading,
Realization Graph work, and Runtime call fixes. It also tracks the
migration to the target below.

### Migration order

1. Define the purpose, boundaries and contracts of each runtime and
   component. Record which state each one owns and which call
   interfaces it provides and uses.
2. Give each runtime an independent entry point and process lifecycle.
   Use the existing implementations for this step.
3. Replace imports between runtime implementations with the process
   contracts below. Verify independent builds and cross-process calls.
4. Port the DB Server (Recorder) to Rust behind the same contract.
   Profile the end-to-end path before choosing any further Rust ports.

### Later runtime structure

**Backend (Control Room)**

- **DB Server (Recorder) · Rust after the boundary work.** Owns the
  live DuckDB database and executes SQL requests. Returns results
  to the caller.
- **DB adapter libraries.** Both are Programmatic L0 library
  Components. Callers import the appropriate library in their own
  Runtime. Each library sends SQL to the Kernel.
  - **Read-only adapter (RO).** Executes read-only queries. It has
    zero Programmatic imports.
  - **Read-write adapter (RW).** Executes queries, writes and publication
    transactions. RO is its only permitted Programmatic import.
- **Source capture (Input Stage) · Rust.** Runs separately from the
  DB Server. Loads Atoms and prepares staging facts for the Realization
  Graph. Sends bounded batches through the DB Server interface.
  - **Filewatcher (Input Monitor).** Triggers the relevant staging
    loader with changed paths inside the Input Stage.
  - **Atom Loader (Vocal Channel).** Reads, hashes and parses Atom
    carriers. Stages carrier paths and hashes, parsed headers and
    bodies, and capture failures.
  - **Realization Graph source capture.** Reads the implementation tree
    and projects folder, file and dependency facts into the staged
    Realization Graph (Spectrograph).
- **Canon builders and loaders · Python.** Build the Canon (Score) from
  staged declarations. Load governing `int` rows through the DB Server.
  - **Model builder and loader (C51).** Compiles Atom schemas, templates,
    allowed values and Relation rules.
  - **Structure builder and loader (C93).** Compiles expected Component
    folders and placement rules.
- **Adapters and tools (Rack) · Python.** Run as separate job processes
  as needed. Provide Atom, Component and Formal Spec lifecycle tools,
  write and atomic-read adapters, Code Analysis and Formal Verification.
- **API Backend Runtime (Interface) · Python initially.** Receives
  frontend requests, dispatches operations and exposes job status.
  - **Orchestrator (Transport).** Runs in the API Backend Runtime
    initially. Owns startup and the DB Watcher. Starts and
    sequences Model, Structure and projection jobs.
    Owns retries, cancellation, foreground Ready and Archive
    completion. Jobs can continue after an API request ends.

**Frontend (Control Surfaces)**

Both frontends call only the API Backend.

- **MCP (Patchbay) · Python.** Handles the MCP protocol for agents.
- **IWE Web (Console) · TypeScript and Svelte.** Handles browser
  interactions.

### Data flow

1. The Atom Loader publishes source facts into `src` and parsed
   carriers into `stg`. On request, the DB Server projects
   admitted Atom facts into `mrt`. The Spectrograph derives staged
   Realization Graph facts from the implementation tree.
2. Publish current Component Manifests from `mrt`. Keep the formal
   declarations in a separate DuckDB projection with one row per
   Component. Include the Component ID, Manifest Ref, formal
   declaration, and hash of that declaration. Prose and carrier
   metadata can change without changing the formal hash.
3. The Orchestrator calls the Structure rebuilder (C93) when a
   formal hash changes. C93 reads the declaration from the database.
   It publishes Structure through the DB Server and records the
   Component ID and last applied Manifest hash in `ops`. Structure
   readers query the published database projection.
4. The Orchestrator calls the Model builder (C51) to load rules
   into `int` and the Tuner to apply those rules to observed state.
   The Tuner submits SQL to the DB Server to publish dependent
   `mrt` and `biz` projections and record their applied inputs.

The Component Manifest input projection requires the admitted Model.
It must be available before the Structure rebuild that uses it. Use a
maintained table if the formal Manifest projection needs physical
materialization.

Use an intermediate processor when DuckDB SQL lacks a required
operation or measured SQL performance misses the target. Load its
results into private `int` tables.

The Input Stage captures Realization Graph source facts in `stg`.
The graph builder (C61) runs outside the IWE Console Runtime. The
Orchestrator calls C61 directly on startup, after relevant source
or Structure changes, and on rebuild requests.

C61 reads committed staged facts and published Structure. It builds
the Realization Graph, including the Call Graph, and submits results
to the Kernel for publication. Console reads the published graph
through API Backend.

The Formal Spec Engine (C75) compiles formal workflows and generates
their Mermaid diagrams. Mermaid generation can be exposed as a Tool
operation when callers need it.

Use the admitted Model compiler for Studio and the image Model build
for releases. Retire the standalone `generate_model` CLI and its
`legacy_model_io` bridge in Tools.

Code Analysis (C73) computes code and test metrics. It reads source
facts and uses the published graph for metrics that depend on graph
edges. C73 publishes its own metrics through the Kernel. C73 also
uses Lean to check recorded traces against compiled workflows.

### Committed Atom source capture

The Input Stage stages the Project's carrier inventory, hashes, parsed
rows and capture failures in DuckDB through RW. Publish each completed
load scope and its generation and coverage in `ops` in one transaction.
Track foreground and Archive coverage so foreground work can proceed first.

The Orchestrator's DB Watcher reads committed generations from DuckDB.
Dependent jobs read the needed inputs for the selected Project
generation through RO. Retire the Beta Worker call to C30 for a
returned source snapshot.

### Published formal inputs

The Input Stage writes Spec rows to `stg` once through the read-write
adapter. C75 reads the committed Spec generation through the
read-only adapter. Model and Structure builders use the same
generation for each build.

Expose current templates, allowed statuses and Project Structure in
DuckDB. Structure exposes Components with their formal Manifests and
bound Solutions. Use small views over admitted `mrt.atoms` for facts
that SQL can derive. Use maintained tables when the projection needs
physical materialization. The Formal Spec Engine can explicitly load
tables after validating the source declarations and compiled results.

Publish related catalog changes together. Consumers read committed
rows as needed. For a pinned check, read the exact Spec revisions
recorded for that check. C73 reads its compiled formal inputs from
the database and runs the implementation or trace checks.

### DB Watcher

The Filewatcher triggers the staging loaders. The loaders write bounded
batches of source data to DuckDB `stg` through RW.

Every 100 ms, the Orchestrator's DB Watcher reads the current formal Spec
section hashes and the last successfully applied hashes from DuckDB in
one query through RO. The input views expose hashes of the formal
sections. The `ops` table records the applied hash per Project, rebuilder,
and input scope. Prose-only changes leave the formal hashes unchanged.

Use a separate Model input view and a Structure input view keyed by
Component. Call the relevant rebuilder for a new or changed hash and
reconcile removed inputs. Pass the Project, input scope, committed
generation, and expected hash. The rebuilder reads that input from
DuckDB. Keep one rebuild in flight per scope.

If the input hash changes before publication, restart the rebuild with
the new input. For database outputs, publish the output and its applied
hash in one transaction. A failed rebuild leaves the previous complete
generation queryable and the work pending.

When expected Structure changes, compare expected and observed folder
paths. Apply required renames through the Component lifecycle tool
after checking the source and destination. On retry, check whether a
rename already took effect. Stage affected paths and regenerate the
dependent projections before marking the hash applied.

Use the Atom staging revision for Atom projection refreshes and the
Spectrograph revision for Realization Graph refreshes.

### Tools and calls

The API Backend routes Workbench requests to C45, source rebuild
requests to the Orchestrator, and Atom lifecycle commands to the
relevant Tool. The Orchestrator starts the Kernel and supplies its
connection to C45. C45 and Tools use the DB adapters for SQL requests.

When opening a Project, the Orchestrator asks C75 to validate the
Project Manifest and return the Project binding. The binding includes
the control root, Atom prefix, instance ID, and exact Manifest Ref
and hash. This works before any Project catalog has been published.

Reuse the binding for normal requests. Re-admit the Project when its
governing Project declarations change.

The Orchestrator may call Programmatic Components through their
declared interfaces. API Backend, MCP and IWE Console are outside
the Orchestrator's outgoing call set.

The Orchestrator schedules rebuilds on the relevant loader or
builder. It starts one-shot workers for full builds and can reuse a
running worker for small batches of changed paths. It checks each
result against the input generation before accepting it.

Canon building produces governing rows for the data pipeline. Formal
Spec Tools create and update Formal Specs and Spec Bind files. Formal
Verification translates Formal Specs and code to Lean and records
evidence from implementation checks.

### Retire API Mixer Beta (C91)

Studio has one API Backend for MCP and IWE Console. Move the Tool
routes and applicable API tests from C91 to that Backend. Carry over
the direct Atom lifecycle endpoints from AN-T-4173 as part of the
migration.

Move OpenAPI generation to the API Backend and update the image build
and image identity inputs. Verify that the packaged OpenAPI document
and both frontends use the supported Backend contract. Then retire
the C91 Runtime, its launch paths, and its Component declarations.

### Atom lifecycle data and receipts

Both Atom lifecycle Tools directly import the Programmatic L0
read-only library and the L1 Atom File Reader and Atom File Writer.
The API Backend passes the Project identity, Kernel endpoint and
C75 validation binding. The Tools open their adapters and use RO
for all database access.

The global runtime setting selects file or database mode for Atom
lookup. Both modes read governing rules and Structure from one
committed Project generation.

**Exact lookup.** In database mode, look up an Atom within its Project
by stable ID or by exact ID, Version and Draft qualifier. Return ID,
Version, Status group and source-relative carrier path. Include
coverage or generation evidence sufficient to establish a unique
selection.

Cover Current/Active, Ready, Draft and Archive where indexed. If
coverage or freshness is unknown, use File Search and File Reader.
Re-read the selected Header and Content with the File Reader under
the write guard. Allocate IDs and Versions and verify writes on disk
in both modes.

**Validation rules.** Publish Status groups and source-to-target
transitions by Atom family and Template. Publish the compiled Header,
Content and authored Relation rules for the applicable Status, plus
the default schema for a SPEC without a Template.

**Placement.** Publish each admitted Component's canonical SPEC carrier
directory and the Project control root, prefix and tier-to-folder
policy. Resolve an Epic companion folder from the actual Current Epic
carrier path.

**Check before write.** For a new or changed formal declaration, send
the candidate Header and Content and governing revision or generation
to C75 for pre-write validation. Use its diagnostics to decide whether
the write can proceed.

**File effects and publication.** The Tool owns the guarded file
operation and verifies its source receipt on disk. Give the File
Writer the exact files in scope. The receipt reports the verified
effects and changed paths.

The Input Stage handles subsequent indexing. A separate publication
result confirms queryability. The Orchestrator owns foreground
Ready and Archive completion. A request to refresh or wait for the
projection has its own result.

### Storage boundaries

Declare two named state channels for Studio storage access. Use the
existing `boundaries.state.channels` grants `r`, `w`, and `rw`.
Bind each grant to an exact root at runtime.

| Channel | Root | Authority |
| --- | --- | --- |
| `RUNTIME_SCRATCH` | Assigned temporary directory or scratch volume | The owning Component can read and write within its assigned root. |
| `PROJECT_MOUNT` | The selected Project inside the mounted Projects directory | Declared File and Directory Readers and Source Loaders can read within scope. Declared Writers can apply authorized changes. The Database File Adapter owns access to the live Project database file. |

Deny Project mount access by default. Each grant binds the calling
Component to the selected Project, an allowed path scope, and the
operations it can perform there. Before any file effect, verify the
binding, operation, and resolved path. Refuse traversal or links
that leave the granted scope, including links into another Project.
Check the source and destination independently for a copy or move.
Temporary paths under the Project mount also use `PROJECT_MOUNT`.

Only the DB Server's Database File Adapter opens the live Project
DuckDB file. Other Components use RO for queries and authorized RW
operations for writes and transactions. Source Loaders can open
private, disposable DuckDB files for staging. They publish bounded
batches to the Project database through RW.

File Reader reads file content and metadata. Directory Reader lists
directories, walks trees, and resolves paths under a bound root.
File Writer and Directory Writer apply authorized Project changes.
Other Packages use the declared interfaces for Project file access.
The Filewatcher reports changed paths to Source Loaders.

Declare the owning Packages, permitted consumers, and operations in
the applicable Component Manifests. Static reports storage imports
outside those scopes. Check filesystem-specific imports and database
drivers without treating general-purpose system modules as effects.

### Runtime contracts

- Enforce zero imports between runtime implementations, including
  runtimes written in the same language.
- Use versioned process interfaces for queries, job requests, job
  results and typed data batches. Each runtime may use its own client
  generated from the interface schemas.
- Route database access through the DB Server. Keep bulk operations
  batched across the process boundary.
- Build each runtime independently in CI. Check imports and package
  dependencies. Exercise calls, transaction behavior, and failure
  recovery across actual process boundaries.

### Release interfaces

Release (C27) belongs to DevOps (C80), outside Studio Programmatic.
Release can call the API Backend directly and use MCP to verify the
agent-facing path. Run qualification through the declared interfaces
of the runtime under test.

For Model parity, use the same frozen source set for both releases.
Compare the selected Model Claim filenames and source hashes.
Replace the previous-image Kernel selector once the supported
previous releases can provide that evidence through MCP or the API
Backend.

### Dev Canary

Dev Canary runs as a local Test Gates suite. Its helpers provision
two temporary Projects and launch one real MCP host for the
shared-runtime case. The suite tests selection and queries.

Use the same Atom ID with different content in the two Projects.
Reject a request with the other Project's instance ID. Confirm that
an edit becomes queryable in its Project and preserves the other
Project's result. The suite owns the fixtures and their cleanup.

### Later separation and Rust ports

Keep the Orchestrator interface focused on job scheduling and state.
Keep protocol and dispatch in the API Backend. If the Orchestrator
needs an independent lifecycle, move it into its own Runtime and
expose its job interface across the process boundary.

Consider Rust for either component only if profiling identifies a
bottleneck in its own work. Verify any further port against the
existing contract and the same end-to-end workload.
