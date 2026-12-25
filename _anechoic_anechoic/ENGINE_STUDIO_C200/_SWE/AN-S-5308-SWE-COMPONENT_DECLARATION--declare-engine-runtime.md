---
atom_family: SPEC
atom_id: AN-S-5308
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 9
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5308@8
---

## Summary

Declare Engine Runtime

## Purpose

Start enabled Projects and shared services, report service status, and schedule processing.
The launched C201 Runtime adopts the resident request process trait. The
per-Project runtime contexts, watcher and in-process workers are not separate
process-role declarations.

Read one explicitly selected Global Runtime settings carrier and select only
its enabled Project roots. The Beta reader takes a top-level TOML
`enabled_projects` array of canonical absolute root paths and deduplicates
exact entries in first-occurrence order. It does not alter the Current
container settings parser. An empty array does not select a default Project.
At each enabled root, require exactly one regular, non-symlink Project
Declaration carrier directly in that directory. Read the literal Project
Identity and startup settings without evaluating authored Lean. Resolve the
control directory from the declared name and root-prefix mode; it must be a
canonical direct child. Verify each declaration and binding before any
Project startup writes or shared service launch. Use separate
admitted database, storage, instance and issued Component handles per Project.
Unlisted Projects do not start or become routable. Stop startup on a missing
or incoherent enabled declaration; do not infer a default Project.

C201 supplies the explicit admitted Project scope for startup and background
work. Only after the enabled Projects reach confirmed Ready, launch one shared
Backend and one MCP process. Backend selects an already-admitted binding and
checks current Project readiness per request; MCP forwards the selector and
credential. A Project DB exit invalidates only that Project's readiness, not
shared service health or unrelated Project readiness.

For the initial Atom publication slice, the Project database is disposable.
Install the image's verified Canonical Model and bootstrap Templates in the
fresh DB. An isolated live test may supply that image payload, the reviewed
catalog, and issued grants through fixtures; DB operations, staging, and
projection still run for real. Canon builders, Backend, and MCP do not run
live in this slice. There is no prior-publication attestation on reopen.

Runtime coordinates fixed catalog installation through the shared Beta
Schema Setup library, one declared owner per invocation. The owner supplies
its issued writer and its exact pinned Table DDL or View DDL declarations;
Runtime and the library do not acquire ownership or create another owner's
objects under their own component identity. Verify each expected owner,
object set, selected database, invocation and confirmed commit before
starting the dependent owner. A schema receipt is not a staging receipt:
bind C211's setup and later staging to C211 authority, C217's to C217, and
C213 bootstrap installation to C213. The receipts need not share a
connection. Unknown installation settlement starts no dependent work and
is not retried. C217 publication objects remain part of its publication,
not fixed startup setup.

Reserve the first C217 job from the exact C211 foreground stage receipt and
the installed bootstrap basis. Runtime becomes Ready only after a matching
C217 publication and C209 commit settle for that job. Match the Project,
Runtime, instance, database/storage, server, selected generation and Model
basis. Verify the stage receipt against C211's issued writer and the
projection receipt against C217's issued writer; their connection IDs are
not interchangeable. A refusal leaves Runtime not Ready; an unknown commit
retains the job without retry or inferred readiness from table reads.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C201"
  parent := "C200"
  name := "Engine Runtime"
  ordered := true
  layer := some 1
  viewpoint_whitelist := ["SWE"]
  order_number := some 1
  execution := some "Process"
```

## Formal Access

```lean
import C200
import Manifest
import ErrorPolicy
import EndpointAdmission
import RuntimeSupervision

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def access := (manifest .engineRuntime).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def process_lifecycle_role : String := "resident_request"

def supervised_services (service : Component) : Bool := runtimeServiceStartup.contains service

def db_adapter_access : List Access := [.dbRead, .dbWrite, .dbProvision]
def file_adapter_access : List Access := [.fileRead, .fileFind]

def component_api :=
  selectedComponentInventory
    ((activeEndpoints.filter isAdmittedEndpoint).map fun endpoint => ⟨endpoint.owner, endpoint.name⟩)
    .engineRuntime

#guard component_api.direct.any (fun entry => entry.declaration.name == "start_project")
#guard !component_api.direct.any (fun entry => entry.declaration.name == "reload_project_manifest")

abbrev c201_start_input := Unit

inductive c201_database_outcome where
  | opened_existing | created_and_opened

inductive c201_startup_outcome where
  | shared_services_ready
  | project_ready (database : c201_database_outcome) (publication : ForegroundReceipt)
  | failed (project : Option String) (error : SharedFailure)

def report_service_status := reportRuntimeChild
```

## Formal Solution

```lean
import c201_contract
import C204
import ServingOwnership
import C211
import C217
import C201

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground (PipelineReply ProjectDatabase startup_writer)
open Anechoic.Programmatic.RuntimeStart (OpenedProjectConnections)
open Anechoic.Programmatic.RuntimeEndpoint (StartLoadersRequest)
open Anechoic.Programmatic.RuntimeProjectAdmission (ConfiguredProject)
open Anechoic.SchemaInstallation (PrepareRequest InstalledSchema)
open Anechoic.BootstrapModel (StartupBasis)
open Anechoic.AnechoicLoad (StagingCommit)
open Anechoic.AtomPublication (ProjectionCommit)
open Anechoic.LocalDatabase (Connection)
open Anechoic.SchemaInstallation.Owned (PreparedOwner requiredObjects)


structure c201_enabled_project_database where
  project_root : String
  database_path : String
  existing_database_at_path : Except String Bool
  anechoic_folder : String
  project_prefix : String

private def c201_enabled_project_database.loader_request (project : c201_enabled_project_database) : StartLoadersRequest :=
  ⟨project.project_root, project.anechoic_folder, project.project_prefix⟩

inductive c201_startup_step where
  | read_startup_file (input : RuntimeStartupRead)
  | start_service (service : Component)
  | await_service_health (service : Component)
  | open_all_project_databases (calls : List (String × List RuntimeDatabaseStart))
  | install_project_schema (project_root : String) (database_path owner : String) (objects : List DataObject)
  | ensure_project_basis (project_root : String) (database_path : String)
  | start_watcher (project_root : String)
  | start_loaders (request : StartLoadersRequest)
  | await_foreground_staging_commit (project_root : String)
  | publish_initial_atoms_and_record_project_readiness (project_root : String)
  deriving DecidableEq, Repr

def db_adapter_calls : List Contract := [provision_database, open_read, read_sql, open_write, write_sql]
def file_adapter_calls : List Contract := [open_file_read, read_file, find_files]
def loader_calls : List Contract := [start_loaders, stop_loaders, load_anechoic]
def builder_calls : List Contract :=
  [build_model, endpointContract compileStructure, endpointContract publishToBeGraph]

private def plan_database_openings (settings : GlobalProjectSettings)
    (databases : List c201_enabled_project_database) :
    Except String (List (String × List RuntimeDatabaseStart)) := do
  if databases.map c201_enabled_project_database.project_root != startupProjectRoots settings then
    throw "Startup database list must match the enabled Projects"
  if (databases.map (·.database_path)).eraseDups.length != databases.length then
    throw "Enabled Projects must not share a database"
  databases.mapM fun project => do
    if !project.loader_request.valid then
      throw s!"Invalid loader inputs for {project.project_root}"
    let operations ← runtimeDatabaseStartup project.database_path project.existing_database_at_path
    pure (project.project_root, operations)

private def plan_project_bootstrap (databases : List c201_enabled_project_database) : List c201_startup_step :=
  databases.flatMap (fun project =>
    (["C211", "C217", "C213"].map fun owner =>
      .install_project_schema project.project_root project.database_path owner (requiredObjects owner)) ++
    [.ensure_project_basis project.project_root project.database_path]) ++
  databases.flatMap (fun project =>
    [.start_watcher project.project_root,
     .start_loaders project.loader_request])

private def plan_foreground_publication
    (databases : List c201_enabled_project_database) : List c201_startup_step :=
  databases.flatMap fun project =>
    [.await_foreground_staging_commit project.project_root,
     .publish_initial_atoms_and_record_project_readiness project.project_root]

def enabled_project_startup_steps (settings : GlobalProjectSettings) (databases : List c201_enabled_project_database) :
    Except String (List c201_startup_step) := do
  let reads := (runtimeStartupReads settings).map c201_startup_step.read_startup_file
  let openings ← plan_database_openings settings databases
  pure (reads ++ [.start_service .dbServer, .await_service_health .dbServer,
    .open_all_project_databases openings] ++
    plan_project_bootstrap databases ++ plan_foreground_publication databases ++
    [.start_service .apiBackend, .await_service_health .apiBackend,
     .start_service .mcp, .await_service_health .mcp])

def run_startup_steps (steps : List c201_startup_step)
    (perform : c201_startup_step → Except String Unit) : Except String Unit :=
  steps.forM perform

def accepts_owner_setup (scope : RuntimeScope) (database : ProjectDatabase)
    (owner : String) (issued_writer : Connection .rw) (setup : PreparedOwner) : Bool :=
  let request := setup.request
  let committed := setup.database_commit
  scope == database.scope && request.schema.scope == scope &&
    request.ownership.ownerComponentId == owner && request.ownership.writer.ownerComponentId == owner &&
    request.ownership.writer.identity == issued_writer.connection_id &&
    issued_writer.matches database.writer.database database.writer.server_instance &&
    committed.connection == issued_writer && committed.transaction_id == request.schema.invocation_id ++ "/schema" &&
    !committed.commit_id.isEmpty && !setup.objects.isEmpty && setup.objects == requiredObjects owner

structure c201_owned_setup where
  owner : String
  issued_writer : Connection .rw
  settled : PreparedOwner

def start_watcher_after_basis (registry : ServingRegistry) (installed : InstalledFramework) (project : ConfiguredProject)
    (state : RuntimeState) (connections : OpenedProjectConnections) (database : ProjectDatabase)
    (setups : List c201_owned_setup) (basis_reply : PipelineReply StartupBasis)
    (staging_writer : Connection .rw) (watcher_id : String) : Option RuntimeState := do
  let boot := project.boot
  let model_setup ← setups.find? (·.owner == "C213")
  let basis ← basis_reply.result.toOption
  if !project.loader_request.valid || !validBoot installed boot || state.stage != .databaseOpen || state.config != some boot || !connections.matches project state database ||
    setups.map (·.owner) != ["C211", "C217", "C213"] ||
    (setups.map (·.issued_writer.connection_id)).eraseDups.length != setups.length ||
    !setups.all (fun entry => entry.settled.request.schema.schema_version == installed.schemaVersion &&
      accepts_owner_setup boot.scope database entry.owner entry.issued_writer entry.settled) ||
    !staging_writer.matches database.writer.database database.writer.server_instance ||
    basis.scope != boot.scope || basis.reader != connections.reader ||
    basis.schema_commit.connection != model_setup.settled.database_commit.connection ||
    basis.schema_commit.transaction_id != model_setup.settled.database_commit.transaction_id ||
    basis.schema_commit.commit_id != model_setup.settled.database_commit.commit_id then none
  else
    let ready := { state with
      stage := .schemaReady
      startupWriter := some (startup_writer staging_writer)
      startupModel := some basis.model_pin
      startupStructure := basis.structure_basis }
    startOwnedWatcher registry installed boot ready watcher_id

structure c201_committed_foreground where
  private mk ::
  dispatch_state : RuntimeState
  staged : StagingCommit

def settle_project_foreground_staging (state : RuntimeState) (batch : LoaderBatch)
    (assigned : LoaderIssueTable) (response : PipelineReply StagingCommit) : Option c201_committed_foreground := do
  if batch.phase != .foreground then none
  else
    let committed ← response.result.toOption
    if state.startupWriter != some (startup_writer committed.database_commit.connection) then none else
    let staged_state ← settleAnechoicLoad state batch assigned committed.batch_commit
    some ⟨staged_state, committed⟩

def start_project_loaders (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState)
    (batch : LoaderBatch) (assigned : LoaderIssueTable)
    (start_source_loaders : StartLoadersRequest → RuntimeEndpoint.Reply StagingCommit)
    (trace : String) : RuntimeEndpoint.Reply c201_committed_foreground := do
  let committed ← start_source_loaders admission.project.loader_request
  let scope := admission.project.boot.scope
  match settle_project_foreground_staging state batch assigned (.ok committed) with
  | some foreground => pure foreground
  | none => throw (.internal_error (.loader_start_outcome_unknown scope) trace)

def record_project_ready_from_atom_commit (state : RuntimeState) (foreground : c201_committed_foreground)
    (projection_database : ProjectDatabase) (request : AtomProjectionRequest)
    (response : PipelineReply ProjectionCommit) : Option RuntimeState := do
  let committed ← response.result.toOption
  let [receipt] := response.confirmed_effects | none
  if state.startupWriter != some (startup_writer foreground.staged.database_commit.connection) ||
      projection_database.scope != request.scope ||
      projection_database.scope != foreground.staged.batch_commit.receipt.scope ||
      !projection_database.writer.matches foreground.staged.database_commit.connection.database
        foreground.staged.database_commit.connection.server_instance ||
      committed.database_commit.connection != projection_database.writer ||
      committed.database_commit.connection.connection_id == foreground.staged.database_commit.connection.connection_id ||
      committed.database_commit.transaction_id != request.jobId ++ "/projection" ||
      committed.database_commit.commit_id.isEmpty ||
      receipt.connection != committed.database_commit.connection ||
      receipt.transaction_id != committed.database_commit.transaction_id ||
      receipt.commit_id != committed.database_commit.commit_id ||
      committed.objects != atomPublicationCatalog then none
  else
    let ready ← foregroundPublication foreground.dispatch_state foreground.staged.batch_commit.receipt
      request committed.publication
    commitForeground state ready

def settle_scheduled_atom_projection (state : RuntimeState) (request : AtomProjectionRequest)
    (response : PipelineReply ProjectionCommit) : Option RuntimeState :=
  let settlement := match response.result with
    | .ok committed => .committed committed.publication
    | .error _ => if response.is_unknown then .unknown else .failed
  settleAtomProjection state request settlement

example :
    db_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any db_adapter_access.contains) &&
    file_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any file_adapter_access.contains) &&
    component_api.component.direct.any (fun endpoint =>
      endpoint.name == project_readiness.name &&
      endpoint.callers.contains (.component .apiBackend) &&
      access endpoint.work) = true := by decide

#guard
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩
      [⟨"/a", "/a/data.db", .ok true, ".anechoic", "AA"⟩,
       ⟨"/b", "/b/data.db", .ok false, "_anechoic_b", "BB"⟩]).toOption =
      some [.read_startup_file .globalSettings, .read_startup_file (.projectManifestIdentity "/a"),
        .read_startup_file (.projectManifestIdentity "/b"),
        .start_service .dbServer, .await_service_health .dbServer, .open_all_project_databases
          [("/a", [.openAt "/a/data.db"]), ("/b", [.createAt "/b/data.db", .openAt "/b/data.db"])],
        .install_project_schema "/a" "/a/data.db" "C211" (requiredObjects "C211"),
         .install_project_schema "/a" "/a/data.db" "C217" (requiredObjects "C217"),
         .install_project_schema "/a" "/a/data.db" "C213" (requiredObjects "C213"),
        .ensure_project_basis "/a" "/a/data.db",
        .install_project_schema "/b" "/b/data.db" "C211" (requiredObjects "C211"),
         .install_project_schema "/b" "/b/data.db" "C217" (requiredObjects "C217"),
         .install_project_schema "/b" "/b/data.db" "C213" (requiredObjects "C213"),
        .ensure_project_basis "/b" "/b/data.db",
        .start_watcher "/a", .start_loaders ⟨"/a", ".anechoic", "AA"⟩,
        .start_watcher "/b", .start_loaders ⟨"/b", "_anechoic_b", "BB"⟩,
        .await_foreground_staging_commit "/a", .publish_initial_atoms_and_record_project_readiness "/a",
        .await_foreground_staging_commit "/b", .publish_initial_atoms_and_record_project_readiness "/b",
        .start_service .apiBackend, .await_service_health .apiBackend,
        .start_service .mcp, .await_service_health .mcp]

#guard
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩ [⟨"/a", "/a/data.db", .ok true, ".anechoic", "AA"⟩]).toOption = none ∧
    (enabled_project_startup_steps ⟨["/a"]⟩ [⟨"/a", "/a/data.db", .error "Path check failed", ".anechoic", "AA"⟩]).toOption =
      none ∧
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩
      [⟨"/a", "/shared.db", .ok true, ".anechoic", "AA"⟩,
       ⟨"/b", "/shared.db", .ok true, ".anechoic", "BB"⟩]).toOption = none

#guard !(enabled_project_startup_steps ⟨["/a"]⟩
  [⟨"/a", "/a/data.db", .ok true, ".anechoic", ""⟩]).isOk

example :
    run_startup_steps [.start_service .apiBackend, .await_service_health .apiBackend,
      .start_service .mcp, .await_service_health .mcp]
      (fun step => match step with
        | .await_service_health .apiBackend => .error "Backend health failed"
        | .start_service .mcp => .error "MCP must not start"
        | _ => .ok ()) = .error "Backend health failed" := rfl
```
