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
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Separate Studio runtimes by responsibility

## Proposal

Give Studio separate runtimes for database execution, source capture,
Canon building, tools and the API Gateway. Host the Orchestrator in
the API Gateway Runtime initially. Put the DB Server in the Kernel.

Use the technical name with its recording-studio name on first use.
For example, use Atom Loader (Vocal Channel).

### Stage 1 scope

AN-T-4147 defines the existing Programmatic Components, their proposed
layer order, and the isolation gate. Start from that tree. Establish
independent Runtimes and remove cross-Runtime imports first. Migrate
the Model and Component Manifests, activate Rust Atom loading, and
move Realization Graph analysis to Rust. Use the Call Graph to fix
Runtime call violations. The structure below describes the later target.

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
  live DuckDB database. Executes queries, batch loads and publication
  transactions.
- **Source capture (Input Stage) · Rust.** Runs separately from the
  DB Server. Loads Atoms and prepares staging facts for the Realization
  Graph. Sends bounded batches through the DB Server interface.
  - **Filewatcher (Input Monitor).** Triggers the relevant staging
    loader with changed paths inside the Input Stage.
  - **Atom Loader (Vocal Channel).** Reads, hashes and parses Atom
    carriers. Stages the parsed header, body and capture failures.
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
- **API Gateway Runtime (Interface) · Python initially.** Handles HTTP
  and MCP client calls, dispatches requests and exposes job status.
  - **Orchestrator (Transport).** Runs in the same process as the
    Gateway initially. Starts and sequences jobs from API calls,
    startup and the DB Watcher. Owns retries, cancellation, foreground
    Ready and Archive completion. Jobs can continue after an API
    request ends.

**Frontend (Control Surfaces)**

- **MCP (Patchbay) · Python.** Exposes the agent-facing interface and
  calls the API Gateway.
- **IWE Web (Console) · TypeScript and Svelte.** Exposes the human-facing
  interface and calls the API Gateway.

### Data flow

1. The Atom Loader loads Atom source facts into `src` and parsed
   carriers into `stg`. The Spectrograph is the Realization Graph
   projection in `stg`, derived from the implementation tree.
2. The DB Watcher reads the committed input state directly from the DB
   Server. The Orchestrator rebuilds affected parts of the Canon and
   loads their governing rules into `int`.
3. The Orchestrator runs the Tuner (Mixdown) for affected projections.
   The Tuner applies the governing rules to the observed state. The
   DB Server executes its DuckDB SQL to publish `mrt`, derive `biz`
   and record `ops`.

Use a transaction to publish the generation and its checkpoint
together. A failed publication leaves the last complete generation
queryable. Bind each build to a specific source capture and Canon.

Use an intermediate processor when DuckDB SQL lacks a required
operation or a benchmark shows that SQL misses the performance target.
Load the processor's results into private `int` tables. Build the
published Realization Graph from the Spectrograph.

### DB Watcher

The Filewatcher triggers the staging loaders. The loaders send bounded
batches to the DB Server. The DB Watcher is a polling loop in the
Orchestrator. About every 100 ms, it reads the current and applied
inputs for the Project in one query.

Use separate Model and Structure input views. Each builder defines
which formal Manifest fields its view exposes. Hash those values
with their Manifest identities, so additions and deletions count.
Keep the current hashes with the committed staging revision.

Use the Atom staging revision for Atom projection refreshes and the
Spectrograph revision for Realization Graph refreshes. A prose-only
edit can advance the Atom revision while the formal input hashes
stay the same.

Record the exact applied revision or hash in `ops` in the same
transaction as the corresponding published output. The Orchestrator
can find pending work after a restart by comparing current and
applied inputs. A newer edit that arrives during a build stays pending.

When the expected Structure changes, compare the expected and
observed folder paths. Apply required folder renames through the
Component lifecycle tool after checking the source and destination.
On retry, check whether a rename already took effect.

Stage the affected paths before regenerating projections that use
those paths. Regenerate any other affected projections from the same
committed inputs.

### Tools and calls

For managed work, the Gateway dispatches the request to the
Orchestrator through an in-process call. The Orchestrator invokes the
selected operation. The operation uses the DB Server for database
access. Query handlers can read the published projection directly.

A lifecycle tool reports the paths it changes. A source-write result
confirms the file change. A publication result confirms that the new
projection is queryable.

Lifecycle tools use the published projection to identify targets.
Give the write adapter the exact files in scope. The adapter checks
the source revision as part of the write operation. A one-file edit
reads one file. A multi-file operation supplies its complete file set.

Canon building produces governing rows for the data pipeline. Formal
Spec tools create and update Formal Specs and Spec Bind files. Formal
Verification translates Formal Specs and code to Lean and records
evidence from implementation checks. The Orchestrator can schedule
each operation as a job.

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

### Later separation and Rust ports

Keep the Orchestrator interface focused on job scheduling and state.
Keep protocol and dispatch in the API Gateway. If the Orchestrator
needs an independent lifecycle, move it into its own Runtime and
expose its job interface across the process boundary.

Consider Rust for either component only if profiling identifies a
bottleneck in its own work. Verify any further port against the
existing contract and the same end-to-end workload.
