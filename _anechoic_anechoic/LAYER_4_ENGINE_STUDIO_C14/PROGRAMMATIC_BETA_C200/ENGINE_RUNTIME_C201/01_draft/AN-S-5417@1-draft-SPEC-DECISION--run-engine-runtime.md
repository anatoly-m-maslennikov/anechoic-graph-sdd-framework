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
import c201_boundaries
import c201_contract

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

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
  | publish_bootstrap_model (project_root : String) (database_path : String)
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
-- After every Open succeeds, the schema Processor installs the AN-T-4513 catalog and Project
-- Model writes the shipped bootstrap Model to its tables via DB Adapter RW.
-- Start the shared watchers and ANECHOIC Loaders once those writes commit.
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
    [.install_project_schema project.project_root project.database_path dataCatalog,
     .publish_bootstrap_model project.project_root project.database_path]) ++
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

-- Engine Runtime calls Atom and Relation Projection after the ANECHOIC Loader
-- commits its initial foreground STG batch. Projection returns its receipt
-- after committing the first queryable Atoms for that Project.
-- Engine Runtime records that receipt in Project state. API Backend reads it
-- through project_readiness for the same Project. GET /health checks the service.
-- Compare Current and Last handled hashes after the bootstrap projection.
-- Queue only changed builders, with Model, Structure, then Formal Spec order.
structure c201_committed_foreground where
  private mk ::
  dispatch_state : RuntimeState
  staged : StagingReceipt

def settle_project_foreground_staging (state : RuntimeState) (batch : LoaderBatch)
    (assigned : LoaderIssueTable) (commit : LoaderCommit) : Option c201_committed_foreground := do
  if batch.phase != .foreground then none
  else
    let staged_state ← settleAnechoicLoad state batch assigned commit
    some ⟨staged_state, commit.receipt⟩

def record_project_ready_from_atom_commit (state : RuntimeState) (foreground : c201_committed_foreground)
    (request : AtomProjectionRequest) (commit : AtomProjectionCommit) :
    Option RuntimeState :=
  (foregroundPublication foreground.dispatch_state foreground.staged request commit).bind (commitForeground state)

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
      component_boundaries endpoint.work) = true := by decide

example :
    (enabled_project_startup_steps ⟨["/a", "/b"]⟩
      [⟨"/a", "/a/data.db", .ok true⟩, ⟨"/b", "/b/data.db", .ok false⟩]).toOption =
      some [.read_startup_file .globalSettings, .read_startup_file (.projectManifestIdentity "/a"),
        .read_startup_file (.projectManifestIdentity "/b"),
        .start_and_probe_db_server, .open_all_project_databases
          [("/a", [.openAt "/a/data.db"]), ("/b", [.createAt "/b/data.db", .openAt "/b/data.db"])],
        .install_project_schema "/a" "/a/data.db" dataCatalog,
        .publish_bootstrap_model "/a" "/a/data.db",
        .install_project_schema "/b" "/b/data.db" dataCatalog,
        .publish_bootstrap_model "/b" "/b/data.db",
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

example :
    let scope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
    let boot : BootInput := ⟨scope, "framework", "settings", "manifest", "shipped",
      ["atoms"], ["src"], ⟨"project-db", "store"⟩, "open", .existing, []⟩
    let running : RuntimeState :=
      { stage := .anechoicRunning, config := some boot, bootstrapManifest := some boot.manifest,
        watcher := some ⟨scope, "watcher", ["atoms"], ["src"]⟩ }
    let batch : LoaderBatch :=
      ⟨scope, "watcher", "staged", none, .foreground, ["atoms"], none, none, none, []⟩
    let assigned : LoaderIssueTable := ⟨scope, ⟨"atom-issues", .anechoicParseIssues, false⟩⟩
    let receipt : StagingReceipt :=
      ⟨scope, .anechoic, "watcher", "staged", none, ["atoms"], [], [], .foreground, none, none, none⟩
    let request : AtomProjectionRequest :=
      ⟨scope, "projection", "staged", boot.manifest, boot.shippedModel, some boot.frameworkVersion⟩
    let commit : AtomProjectionCommit := ⟨request, .atomProjection, "published"⟩
    let checked : Option Bool := do
      let foreground ← settle_project_foreground_staging running batch assigned ⟨receipt, "atom-issues"⟩
      let state := foreground.dispatch_state
      let concurrent_state ← settleAnechoicLoad state
        { batch with phase := .continuous, previousGeneration := some "staged", generation := "later-staging" }
        assigned ⟨
          { receipt with phase := .continuous, previousGeneration := some "staged", generation := "later-staging" },
          "atom-issues"⟩
      let ready ← record_project_ready_from_atom_commit concurrent_state foreground request commit
      pure (!state.apiReady && ready.foregroundReadyFor scope && ready.anechoicPin == some "later-staging" &&
        (record_project_ready_from_atom_commit state foreground request
          { commit with request := { request with jobId := "other-projection" } }).isNone &&
        (record_project_ready_from_atom_commit { state with foregroundPin := none } foreground request commit).isNone)
    checked.getD false &&
      (settle_project_foreground_staging running { batch with phase := .archiveComplete } assigned
        ⟨{ receipt with phase := .archiveComplete }, "atom-issues"⟩).isNone &&
      (settle_project_foreground_staging running batch assigned
        ⟨{ receipt with generation := "other-stage" }, "atom-issues"⟩).isNone = true := by decide
```
