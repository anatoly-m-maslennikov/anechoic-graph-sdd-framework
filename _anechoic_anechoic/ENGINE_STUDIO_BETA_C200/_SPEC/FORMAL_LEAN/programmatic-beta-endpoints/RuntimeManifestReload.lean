import RuntimeEndpoint

namespace Anechoic.Programmatic.RuntimeManifestReload

open FormalSpec

structure AcceptedReload where
  state : RuntimeState
  receipt : ManifestCommit

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "reload_project_manifest" ManifestCommit
  output := RuntimeEndpoint.Reply AcceptedReload
  typed_errors := RuntimeEndpoint.typed_errors AcceptedReload
  side_effects := .none
  owner_effect := .accept_manifest_reload

def solution_type (spec : RuntimeEndpoint.Contract) : Type :=
  RuntimeState → spec.input.parameters → spec.output

def accept_committed_reload (state : RuntimeState) (receipt : ManifestCommit) :
    RuntimeEndpoint.Reply AcceptedReload := do
  let some accepted := acceptManifest state receipt
    | throw (.invalid_input "Project Manifest commit does not match the Runtime input")
  pure ⟨accepted, receipt⟩

end Anechoic.Programmatic.RuntimeManifestReload
