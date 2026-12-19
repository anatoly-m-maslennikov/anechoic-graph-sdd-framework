import RuntimeProjectAdmission

namespace Anechoic.Programmatic.RuntimeStop

open FormalSpec RuntimeEndpoint
open RuntimeProjectAdmission (ProjectAdmission)

/-- Only the serving process owner can observe settlement for the requested Runtime. -/
inductive OwnerObservation where
  | refused
  | unknown
  | stopped (scope : RuntimeScope) (watcher : Option String) (terminal : RuntimeState)

structure StoppedProject where
  private mk ::
  scope : RuntimeScope
  registry : ServingRegistry

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.external "operator"]
  input := .call "stop_project" RuntimeScope
  output := Reply StoppedProject
  typed_errors := typed_errors StoppedProject
  side_effects := .none
  owner_effect := .stop_owned_project

def solution_type (contract : RuntimeEndpoint.Contract) : Type :=
  ProjectAdmission → ServingRegistry → RuntimeState →
    (StopLoadersRequest → Reply Unit) → (RuntimeScope → OwnerObservation) → String →
    contract.input.parameters → contract.output

def stop_owned_project (admission : ProjectAdmission) (registry : ServingRegistry) (state : RuntimeState)
    (stop_loaders : StopLoadersRequest → Reply Unit) (stop : RuntimeScope → OwnerObservation) (trace : String) (scope : RuntimeScope) : Reply StoppedProject := do
  if !ownsServingProject registry scope || admission.project.boot.scope != scope ||
      state.config.map BootInput.scope != some scope then
    throw (.invalid_input "Invalid Project stop scope")
  if state.watcher.isSome then
    stop_loaders ⟨admission.project.root⟩
  let unknown := CallError.internal_error (.stop_outcome_unknown scope) trace
  match stop scope with
  | .refused => throw (.internal_error .stop_refused trace)
  | .unknown => throw unknown
  | .stopped settled watcher terminal =>
    if watcher != state.watcher.map WatcherAdmission.id || terminal.watcher.isSome || terminal.config.isSome then
      throw unknown
    match releaseServingProject registry scope settled terminal with
    | some released => pure ⟨scope, released⟩
    | none => throw unknown

end Anechoic.Programmatic.RuntimeStop
