---
atom_family: SPEC
atom_id: AN-S-5417
container:
  component: C201
tier: 1
context:
  template: DECISION
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-05T15:40:53.031453+00:00'
---

## Summary

Run Engine Runtime

## Claim

### Prose Claim

Engine Runtime starts the shared services. Each enabled Project enters
Runtime through its Project Manifest.

### Formal Claim

#### Startup

```lean
import c201_contract
import C204
import ServingOwnership
import C211
import C217

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground (PipelineReply ProjectDatabase)
open Anechoic.SchemaInstallation (PrepareRequest InstalledSchema)
open Anechoic.BootstrapModel (StartupBasis)
open Anechoic.AnechoicLoad (StagingCommit)
open Anechoic.AtomPublication (ProjectionCommit)

-- Start is the Engine Runtime process entry point.

structure c201_enabled_project_database where
  project_root : String
  database_path : String
  existing_database_at_path : Except String Bool

inductive c201_startup_step where
  | read_startup_file (input : RuntimeStartupRead)
  | start_and_probe_db_server
  | open_all_project_databases (calls : List (String × List RuntimeDatabaseStart))
  | install_project_schema (project_root : String) (database_path : String) (objects : List DataObject)
  | ensure_project_basis (project_root : String) (database_path : String)
  | start_watcher_and_anechoic_loader (project_root : String)
  | start_and_probe_backend_then_mcp
  | await_foreground_staging_commit (project_root : String)
  | publish_initial_atoms_and_record_project_readiness (project_root : String)
  deriving DecidableEq, Repr

def db_adapter_calls : List Contract := [provision_database, open_read, read_sql, open_write, write_sql]
def file_adapter_calls : List Contract := [open_file_read, read_file, find_files]
def loader_calls : List Contract := [load_anechoic, load_implementation]
def builder_calls : List Contract :=
  [build_model, endpointContract compileStructure, endpointContract publishToBeGraph]

-- Advance only after the current step succeeds. Use File Adapter RO for global
-- settings, enabled Project Manifest identities, and DB path checks.
-- After DB Server health succeeds, use the DB Adapter to create missing DBs
-- and open all DBs at their configured paths. Stop startup on the first error.
-- After Open, prepare the catalog and read the committed Model and Structure bases.
-- Initialize them from the shipped bundle only if absent.
-- Start the same watcher and loader on the resulting Model basis.
-- Start API Backend, then MCP. Check each service's health before using it.
private def plan_database_openings (settings : GlobalProjectSettings)
    (databases : List c201_enabled_project_database) :
    Except String (List (String × List RuntimeDatabaseStart)) := do
  if databases.map c201_enabled_project_database.project_root != startupProjectRoots settings then
    throw "Startup database list must match the enabled Projects"
  databases.mapM fun project => do
    let operations ← runtimeDatabaseStartup project.database_path project.existing_database_at_path
    pure (project.project_root, operations)

private def plan_project_bootstrap (databases : List c201_enabled_project_database) : List c201_startup_step :=
  databases.flatMap (fun project =>
    [.install_project_schema project.project_root project.database_path stageOneStartupCatalog,
     .ensure_project_basis project.project_root project.database_path]) ++
  databases.map (fun project => .start_watcher_and_anechoic_loader project.project_root)

private def plan_foreground_publication
    (databases : List c201_enabled_project_database) : List c201_startup_step :=
  databases.flatMap fun project =>
    [.await_foreground_staging_commit project.project_root,
     .publish_initial_atoms_and_record_project_readiness project.project_root]

def enabled_project_startup_steps (settings : GlobalProjectSettings) (databases : List c201_enabled_project_database) :
    Except String (List c201_startup_step) := do
  let reads := (runtimeStartupReads settings).map c201_startup_step.read_startup_file
  let openings ← plan_database_openings settings databases
  pure (reads ++ [.start_and_probe_db_server, .open_all_project_databases openings] ++
    plan_project_bootstrap databases ++
    [.start_and_probe_backend_then_mcp] ++ plan_foreground_publication databases)

-- Startup uses the same handoff for an existing basis or a newly initialized Model.
def start_watcher_after_basis (registry : ServingRegistry) (installed : InstalledFramework) (boot : BootInput)
    (state : RuntimeState) (database : ProjectDatabase) (schema_request : PrepareRequest)
    (schema_reply : PipelineReply InstalledSchema) (basis_reply : PipelineReply StartupBasis)
    (watcher_id : String) : Option RuntimeState := do
  let schema ← schema_reply.result.toOption
  let basis ← basis_reply.result.toOption
  if !validBoot installed boot || state.stage != .databaseOpen || state.config != some boot || !state.databaseOpening.any (verifiesOpening boot.openingCall) ||
    database.scope != boot.scope || schema_request.scope != boot.scope ||
    schema.request != schema_request || schema_request.schema_version != installed.schemaVersion ||
    !acceptsStageOneSchema schema.objects || schema.database_commit.connection != database.writer ||
    basis.scope != boot.scope || basis.schema_commit.connection != schema.database_commit.connection ||
    basis.schema_commit.transaction_id != schema.database_commit.transaction_id ||
    basis.schema_commit.commit_id != schema.database_commit.commit_id then none
  else
    let ready := { state with
      stage := .schemaReady
      startupModel := some basis.model_pin
      startupStructure := basis.structure_basis }
    startOwnedWatcher registry installed boot ready watcher_id

-- Engine Runtime calls Atom and Relation Projection after the ANECHOIC Loader
-- commits its initial foreground STG batch. Projection returns its receipt
-- after committing the first queryable Atoms for that Project.
-- Engine Runtime records that receipt in Project state. API Backend reads it
-- through project_readiness for the same Project. GET /health checks the service.
-- Compare Current and Last handled hashes after the bootstrap projection.
-- Queue changed builders. Model reads the committed Atom projection.
-- After a Model change commits, queue Structure and Formal Spec in that order.
-- Run both even when their own formal-section hashes are unchanged.
-- When the effective Model and Templates basis changes, keep the admitted
-- STG generation available and queue C217 against the new basis.
-- Start Structure and Formal Spec from the matching C217 publication.
-- Finish the current chain before dispatching a newer queued Model build.
-- A later C211 staging generation can queue while this build settles.
-- Apply a queued Project Manifest change after the running chain finishes.
-- Use each newer complete input to update the one pending automatic build.
-- When the current chain finishes, run the pending build once on those inputs.
-- Hold one published Atom projection throughout the Canon build.
-- If Structure fails, publish queued Atoms using the Model that C213 committed.
-- Keep the admitted STG snapshot readable under its C211 receipt until refresh settles.
structure c201_committed_foreground where
  private mk ::
  dispatch_state : RuntimeState
  staged : StagingCommit

def settle_project_foreground_staging (state : RuntimeState) (batch : LoaderBatch)
    (assigned : LoaderIssueTable) (response : PipelineReply StagingCommit) : Option c201_committed_foreground := do
  if batch.phase != .foreground then none
  else
    let committed ← response.result.toOption
    let staged_state ← settleAnechoicLoad state batch assigned committed.batch_commit
    some ⟨staged_state, committed⟩

def record_project_ready_from_atom_commit (state : RuntimeState) (foreground : c201_committed_foreground)
    (request : AtomProjectionRequest) (response : PipelineReply ProjectionCommit) :
    Option RuntimeState := do
  let committed ← response.result.toOption
  if committed.database_commit.connection != foreground.staged.database_commit.connection ||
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

-- Use the same watcher once Model, Structure, and Architecture have published
-- compatible outputs. Return one explicit error on failure.
def can_start_implementation_loader (model_published structure_compatible architecture_compatible : Bool) : Bool :=
  model_published && structure_compatible && architecture_compatible

-- Check the Solution's Adapter calls and Backend readiness handoff against the Manifest.
example :
    db_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any db_adapter_access.contains) &&
    file_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any file_adapter_access.contains) &&
    component_api.component.direct.any (fun endpoint =>
      endpoint.name == project_readiness.name &&
      endpoint.callers.contains (.component .apiBackend) &&
      access endpoint.work) = true := by decide

example :
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩
      [⟨"/a", "/a/data.db", .ok true⟩, ⟨"/b", "/b/data.db", .ok false⟩]).toOption =
      some [.read_startup_file .globalSettings, .read_startup_file (.projectManifestIdentity "/a"),
        .read_startup_file (.projectManifestIdentity "/b"),
        .start_and_probe_db_server, .open_all_project_databases
          [("/a", [.openAt "/a/data.db"]), ("/b", [.createAt "/b/data.db", .openAt "/b/data.db"])],
        .install_project_schema "/a" "/a/data.db" stageOneStartupCatalog,
        .ensure_project_basis "/a" "/a/data.db",
        .install_project_schema "/b" "/b/data.db" stageOneStartupCatalog,
        .ensure_project_basis "/b" "/b/data.db",
        .start_watcher_and_anechoic_loader "/a", .start_watcher_and_anechoic_loader "/b",
        .start_and_probe_backend_then_mcp, .await_foreground_staging_commit "/a",
        .publish_initial_atoms_and_record_project_readiness "/a",
        .await_foreground_staging_commit "/b",
        .publish_initial_atoms_and_record_project_readiness "/b"] := by decide

example :
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩ [⟨"/a", "/a/data.db", .ok true⟩]).toOption = none ∧
    (enabled_project_startup_steps ⟨["/a"]⟩ [⟨"/a", "/a/data.db", .error "Path check failed"⟩]).toOption =
      none := by decide

example : can_start_implementation_loader true true false = false ∧
    can_start_implementation_loader true true true = true := by decide

```
