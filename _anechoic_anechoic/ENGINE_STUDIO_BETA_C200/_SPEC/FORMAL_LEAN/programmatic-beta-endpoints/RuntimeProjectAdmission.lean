import RuntimeEndpoint
import LocalDatabase

namespace Anechoic.Programmatic.RuntimeProjectAdmission

open FormalSpec RuntimeEndpoint

structure Request where
  project_root : String
  manifest_sha256 : String

/-- The Runtime obtains this binding from its admitted startup reads. -/
structure ConfiguredProject where
  root : String
  boot : BootInput
  anechoic_folder : String
  project_prefix : String
  database_path : String

def ConfiguredProject.loader_request (project : ConfiguredProject) : StartLoadersRequest :=
  ⟨project.root, project.anechoic_folder, project.project_prefix⟩

structure StartupInputs where
  settings : GlobalProjectSettings
  settings_basis : String
  installed : InstalledFramework
  projects : List ConfiguredProject

structure ProjectAdmission where
  private mk ::
  project : ConfiguredProject
  registry : ServingRegistry

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract where
  binding := binding
  call_scope := .process
  caller := .only [.external "operator", .component (displayName .apiBackend)]
  input := .call "admit_project" Request
  output := Reply ProjectAdmission
  typed_errors := typed_errors ProjectAdmission
  side_effects := .none
  owner_effect := .bind_project

def solution_type (contract : RuntimeEndpoint.Contract) : Type :=
  StartupInputs → ServingRegistry → String → contract.input.parameters → contract.output

private def bind_enabled_project (inputs : StartupInputs) (request : Request) (trace : String) : Reply ConfiguredProject := do
  if request.manifest_sha256.trimAscii.isEmpty || !request.project_root.startsWith "/" ||
      !(startupProjectRoots inputs.settings).contains request.project_root then
    throw (.invalid_input "Project root or Manifest is outside enabled settings")
  match inputs.projects.filter (·.root == request.project_root) with
  | [project] =>
    let bindings := inputs.projects.filter (fun candidate => candidate.boot.scope.project == project.boot.scope.project)
    if bindings.length != 1 || project.boot.settings != inputs.settings_basis || !validBoot inputs.installed project.boot then
      throw (.internal_error .invalid_settings_basis trace)
    if !project.loader_request.valid || !(Anechoic.LocalDatabase.DatabasePath.valid ⟨project.database_path⟩) then
      throw (.invalid_input "Invalid ANECHOIC folder, Project prefix, or database path")
    if project.boot.manifest != request.manifest_sha256 then
      throw (.invalid_input "The Project Manifest changed")
    pure project
  | _ => throw (.internal_error .invalid_settings_basis trace)

def admit_enabled_project (inputs : StartupInputs) (registry : ServingRegistry) (trace : String)
    (request : Request) : Reply ProjectAdmission := do
  let project ← bind_enabled_project inputs request trace
  let scope := project.boot.scope
  match claimServingProject registry scope with
  | some claimed => pure ⟨project, claimed⟩
  | none => throw (.internal_error (.conflicting_project_binding scope.project) trace)

end Anechoic.Programmatic.RuntimeProjectAdmission
