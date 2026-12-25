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
  status: draft
  version: 10
  updated_at: '2026-12-25T23:59:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5308@9
---

## Summary

Declare Engine Runtime

## Purpose

C201 is the Engine Runtime coordinator. It reads one explicitly selected
Global Runtime settings carrier, reads each selected Project Manifest through
C210 and the Runtime parser, and selects, starts, registers, and stops only
admitted Project runtimes. The launched C201 Runtime adopts the resident
request process trait; each admitted Project owns its own Runtime scope,
queue, watcher, and in-process workers. These contexts are not separate
process-role declarations.

The Global settings reader accepts only the top-level TOML `enabled_projects`
array of canonical absolute roots, deduplicated in first-occurrence order. It
does not alter the Current container settings parser; an empty array selects
no default Project. At each enabled root, require exactly one regular,
non-symlink Project Declaration carrier directly in that directory. Read the
literal Project Identity and startup settings without evaluating authored
Lean. Resolve the control directory from the declared name and root-prefix
mode; it must be a canonical direct child. Verify every declaration, C210
manifest read, and binding before Project startup work. Unlisted Projects do
not start or become routable; a missing or incoherent enabled declaration
fails admission rather than inferring a default.

Before dispatch, each admitted Project Runtime receives one internal,
explicit database-mode descriptor: `fresh` or `existing`. It uses C202 and
C209 to execute exactly that mode: fresh creates then opens the selected
database; existing only opens the selected database. The descriptor is
admission evidence, not a new public endpoint or a Global-settings selector.
Existence evidence validates the declared branch but never chooses or falls
back to the other one. In existing mode, retained installed Model and schema
basis must be verified before that Project can reach Ready. The currently
packaged grant-issuer, catalog closure, `ProjectingRuntime.start_with_projection`,
and caller path remain fresh-only; this Draft requires no claim that packaged
reopen support already exists.

Each admitted Project Runtime, not the Engine plan, owns its singular
provision/open branch, retained-basis verification, queue, watcher, loaders,
and settlement. It uses only already-adopted internal builder handoffs; no
Stage 1 Architecture builder call is typed, so this Draft leaves that handoff
as an explicit gap rather than naming an excluded public endpoint. It records
Ready only from matching C211 foreground and C217 publication/C209 commit
evidence for the same Project Runtime, instance, database/storage, server,
selected generation, and Model basis. Failure, unknown settlement, or
shutdown leaves that Project not Ready and stops its owned work without retry
or replay.

Backend calls and routing, and concrete C221, C214, and C218 construction,
are not Engine Runtime or Project Runtime duties. Their owners may consume
matching Ready evidence through their own declared ports. Public MCP
contracts and routing remain unchanged.

Only the fresh Project Runtime branch coordinates fixed catalog installation
through the shared Beta Schema Setup library, one declared owner per
invocation, then installs the shipped Model/Templates. The existing branch
performs neither fresh setup nor Model initialization: it verifies its
retained installed schema and Model basis before watcher startup. The owner
supplies its issued writer and exact pinned Table DDL or View DDL declarations;
Runtime and the library do not acquire ownership or create another owner's
objects under their own component identity. A schema receipt is not a staging
receipt: bind C211's setup and later staging to C211 authority, C217's to
C217, and C213 bootstrap installation to C213. The receipts need not share a
connection. Unknown installation settlement starts no dependent work and is
not retried. C217 publication objects remain part of its publication, not
fixed startup setup.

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

def db_adapter_access : List Access := [.dbRead, .dbWrite, .dbProvision]
def file_adapter_access : List Access := [.fileRead, .fileFind]

def component_api :=
  selectedComponentInventory
    ((activeEndpoints.filter isAdmittedEndpoint).map fun endpoint => ⟨endpoint.owner, endpoint.name⟩)
    .engineRuntime

#guard component_api.direct.any (fun entry => entry.declaration.name == "start_project")
#guard !component_api.direct.any (fun entry => entry.declaration.name == "reload_project_manifest")

abbrev c201_start_input := Unit

inductive c201_database_mode where
  | fresh | existing
  deriving DecidableEq, Repr

inductive c201_database_outcome where
  | opened_existing | created_and_opened

inductive c201_startup_outcome where
  | project_ready (database : c201_database_outcome) (publication : ForegroundReceipt)
  | failed (project : Option String) (error : SharedFailure)
  | stopped (project : String)

/-- Mode is admitted Project-startup evidence, not a public/settings selector. -/
def c201_database_mode.operations : c201_database_mode → String → List RuntimeDatabaseStart
  | .fresh, path => [.createAt path, .openAt path]
  | .existing, path => [.openAt path]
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


structure c201_project_runtime_descriptor where
  admission : RuntimeProjectAdmission.ProjectAdmission
  database_mode : c201_database_mode
  /-- Admission evidence validates the declared mode; it never selects it. -/
  existing_database_at_path : Except String Bool

private def c201_project_runtime_descriptor.project (descriptor : c201_project_runtime_descriptor) : ConfiguredProject :=
  descriptor.admission.project

inductive c201_engine_startup_step where
  | read_startup_file (input : RuntimeStartupRead)
  | handoff_admitted_project (scope : RuntimeScope)
  | register_returned_readiness (scope : RuntimeScope)
  deriving Repr

inductive c201_project_runtime_step where
  | provision_and_open_fresh (database_path : String)
  | open_existing (database_path : String)
  | install_fresh_schema (owner : String) (objects : List DataObject)
  | initialize_fresh_model
  | verify_retained_schema_and_model
  | start_owned_queue
  | start_owned_watcher
  | start_owned_loaders (request : StartLoadersRequest)
  | await_foreground_staging_commit
  | publish_and_settle_ready
  deriving DecidableEq, Repr

structure c201_project_runtime_result where
  scope : RuntimeScope
  readiness : ForegroundReceipt

def db_adapter_calls : List Contract := [provision_database, open_read, read_sql, open_write, write_sql]
def file_adapter_calls : List Contract := [open_file_read, read_file, find_files]
def loader_calls : List Contract := [start_loaders, stop_loaders, load_anechoic]

/-- Later builder dispatch is an adopted internal handoff, not a Stage 1 public call.
    No typed internal Architecture-builder call exists, so that later handoff remains a gap. -/
abbrev c201_adopted_builder_handoff := RuntimeFormalDispatch.Handoff
abbrev c201_loader_port := StartLoadersRequest → RuntimeEndpoint.Reply StagingCommit

def project_queue (descriptor : c201_project_runtime_descriptor) : RuntimeFormalDispatch.Queue :=
  { scope := descriptor.project.boot.scope }

def owns_project_queue (descriptor : c201_project_runtime_descriptor) (queue : RuntimeFormalDispatch.Queue) : Bool :=
  queue.scope == descriptor.project.boot.scope

def engine_startup_plan (settings : GlobalProjectSettings) (descriptors : List c201_project_runtime_descriptor) :
    Option (List c201_engine_startup_step) :=
  if descriptors.map (·.project.root) != startupProjectRoots settings then none
  else some ((runtimeStartupReads settings).map c201_engine_startup_step.read_startup_file ++
    descriptors.map (fun descriptor => .handoff_admitted_project descriptor.project.boot.scope))

def c201_database_operations (mode : c201_database_mode) (present : Bool) (path : String) :
    Except String (List RuntimeDatabaseStart) :=
  match mode, present with
  | .fresh, false => pure (c201_database_mode.operations .fresh path)
  | .existing, true => pure (c201_database_mode.operations .existing path)
  | .fresh, true => throw "Fresh Project database already exists"
  | .existing, false => throw "Existing Project database is absent"

def project_runtime_startup_plan (descriptor : c201_project_runtime_descriptor) :
    Except String (List c201_project_runtime_step) := do
  let project := descriptor.project
  if !project.loader_request.valid then throw "Invalid admitted Project loader inputs"
  let present ← descriptor.existing_database_at_path
  let operations ← c201_database_operations descriptor.database_mode present project.database_path
  match operations with
  | [.createAt _, .openAt _] => pure ([.provision_and_open_fresh project.database_path] ++
      (["C211", "C217", "C213"].map fun owner => .install_fresh_schema owner (requiredObjects owner)) ++
      [.initialize_fresh_model, .start_owned_queue, .start_owned_watcher,
       .start_owned_loaders project.loader_request, .await_foreground_staging_commit,
       .publish_and_settle_ready])
  | [.openAt _] => pure [.open_existing project.database_path, .verify_retained_schema_and_model,
      .start_owned_queue, .start_owned_watcher, .start_owned_loaders project.loader_request,
      .await_foreground_staging_commit, .publish_and_settle_ready]
  | _ => throw "Invalid admitted Project database branch"

def register_returned_project_readiness (descriptor : c201_project_runtime_descriptor)
    (result : c201_project_runtime_result) : Bool :=
  result.scope == descriptor.project.boot.scope && result.readiness.scope == result.scope

def engine_register_project_runtime (descriptor : c201_project_runtime_descriptor)
    (result : c201_project_runtime_result) : Option c201_engine_startup_step :=
  if register_returned_project_readiness descriptor result then
    some (.register_returned_readiness result.scope)
  else none

def run_project_runtime_steps (steps : List c201_project_runtime_step)
    (perform : c201_project_runtime_step → Except String Unit) : Except String Unit :=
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
    (start_source_loaders : c201_loader_port)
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

/-- Ready inherits AtomProjection's exact retained Model-basis check: the request
    model must equal `startupModel` recorded from the admitted installed basis. -/
def c201_ready_from_matching_publication (state : RuntimeState) (foreground : c201_committed_foreground)
    (database : ProjectDatabase) (request : AtomProjectionRequest)
    (response : PipelineReply ProjectionCommit) : Option RuntimeState :=
  record_project_ready_from_atom_commit state foreground database request response

/-- Delegates shutdown to the existing typed Project Runtime stop transition;
    C201 adds no retry or replay transition. -/
def stop_project_runtime := RuntimeStop.stop_owned_project

example :
    db_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any db_adapter_access.contains) &&
    file_adapter_calls.all (fun call =>
      (adapterAction call.owner call.name).any file_adapter_access.contains) &&
    component_api.component.direct.any (fun endpoint =>
      endpoint.name == project_readiness.name &&
      endpoint.callers.contains (.component .apiBackend) &&
      access endpoint.work) = true := by decide

example : c201_database_operations .fresh false "/a/data.db" =
    .ok [.createAt "/a/data.db", .openAt "/a/data.db"] := rfl

example : c201_database_operations .existing true "/a/data.db" =
    .ok [.openAt "/a/data.db"] := rfl

example : (c201_database_operations .fresh true "/a/data.db").isOk = false := rfl

example : (c201_database_operations .existing false "/a/data.db").isOk = false := rfl

example (descriptor : c201_project_runtime_descriptor) :
    owns_project_queue descriptor (project_queue descriptor) = true := by
  simp [owns_project_queue, project_queue]

example (descriptor : c201_project_runtime_descriptor) (readiness : ForegroundReceipt) :
    register_returned_project_readiness descriptor ⟨descriptor.project.boot.scope, readiness⟩ =
      (readiness.scope == descriptor.project.boot.scope) := by
  simp [register_returned_project_readiness]

example :
    run_project_runtime_steps [.start_owned_queue, .start_owned_watcher,
      .start_owned_loaders ⟨"/a", ".anechoic", "AA"⟩]
      (fun step => match step with
        | .start_owned_watcher => .error "Watcher failed"
        | .start_owned_loaders _ => .error "Loader must not start"
        | _ => .ok ()) = .error "Watcher failed" := rfl
```
