import RuntimeProjectAdmission
import BootstrapModelSolution

namespace Anechoic.Programmatic.RuntimeStart

open FormalSpec RuntimeEndpoint
open RuntimeProjectAdmission (ProjectAdmission ConfiguredProject)
open Anechoic.LocalDatabase (Connection)
open Anechoic.Foreground (PipelineReply ProjectDatabase)
open Anechoic.SchemaInstallation (InstalledSchema)
open Anechoic.BootstrapModel (StartupBasis)

structure OpenedProjectConnections where
  opening : DatabaseOpening
  reader : Connection .ro
  writer : Connection .rw

def OpenedProjectConnections.matches (connections : OpenedProjectConnections)
    (project : ConfiguredProject) (state : RuntimeState) (database : ProjectDatabase) : Bool :=
  state.databaseOpening == some connections.opening &&
    verifiesOpening project.boot.openingCall connections.opening &&
    connections.reader.connection_id == connections.opening.connection.handle &&
    connections.reader.matches ⟨project.database_path⟩ connections.writer.server_instance &&
    connections.writer.matches ⟨project.database_path⟩ connections.reader.server_instance &&
    connections.writer.connection_id != connections.reader.connection_id &&
    connections.writer == database.writer && database.scope == project.boot.scope

def initialize_project_catalog (project : ConfiguredProject) (state : RuntimeState)
    (connections : OpenedProjectConnections) (database : ProjectDatabase)
    (install : ProjectDatabase → PipelineReply InstalledSchema)
    (load_basis : ProjectDatabase → Connection .ro → InstalledSchema → PipelineReply StartupBasis)
    (trace : String) : PipelineReply (InstalledSchema × StartupBasis) :=
  if state.stage != .databaseOpen || state.config != some project.boot ||
      !connections.matches project state database then
    .failure (.internal_error .wrong_database_request trace)
  else (install database).and_then fun schema =>
    (load_basis database connections.reader schema).and_then fun basis => .ok (schema, basis)

structure Request where
  scope : RuntimeScope
  project_root : String
  framework_version : String
  manifest_sha256 : String
  settings_sha256 : String
  bootstrap_model_sha256 : String
  database : DatabaseTarget

inductive StartupStatus where
  | starting
  | ready (foreground : ForegroundReceipt)

structure StartedProject where
  state : RuntimeState
  status : StartupStatus

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.external "operator", .component (displayName .apiBackend)]
  input := .call "start_project" Request
  output := Reply StartedProject
  typed_errors := typed_errors StartedProject
  side_effects := .none
  owner_effect := .start_project

def solution_type (contract : RuntimeEndpoint.Contract) : Type :=
  InstalledFramework → ProjectAdmission → ServingRegistry → RuntimeState → String →
    contract.input.parameters → contract.output

private def matches_admission (request : Request) (selected : ConfiguredProject) : Bool :=
  let boot := selected.boot
  request.project_root == selected.root && request.scope == boot.scope &&
    request.framework_version == boot.frameworkVersion && request.manifest_sha256 == boot.manifest &&
    request.settings_sha256 == boot.settings && request.bootstrap_model_sha256 == boot.shippedModel &&
    request.database == boot.database

private def read_started_project (state : RuntimeState) (boot : BootInput) : Reply StartedProject := do
  if state.config != some boot || state.stage == .terminated then
    throw (.invalid_input "Start request is outside this Runtime instance")
  let status := match state.foreground.filter state.matchesForeground with
    | some receipt => StartupStatus.ready receipt
    | none => .starting
  pure ⟨state, status⟩

/-- Accept startup into the Runtime state machine. The startup Solution owns later
    database, Model, watcher, load and projection transitions. -/
def start_admitted_project (installed : InstalledFramework) (admission : ProjectAdmission)
    (registry : ServingRegistry) (state : RuntimeState) (trace : String) (request : Request) :
    Reply StartedProject := do
  let selected := admission.project
  let boot := selected.boot
  if !matches_admission request selected || !ownsServingProject registry boot.scope then
    throw (.invalid_input "Start request does not match the admitted Project")
  if !validBoot installed boot then
    throw (.internal_error .invalid_settings_basis trace)
  if state.stage != .stopped then read_started_project state boot
  else if state.config.isSome || state.stoppedScope.isSome then
    throw (.internal_error .invalid_settings_basis trace)
  else
    match step installed boot state (.loadBootstrap boot) with
    | some starting => pure ⟨starting, .starting⟩
    | none => throw (.internal_error .invalid_settings_basis trace)

end Anechoic.Programmatic.RuntimeStart
