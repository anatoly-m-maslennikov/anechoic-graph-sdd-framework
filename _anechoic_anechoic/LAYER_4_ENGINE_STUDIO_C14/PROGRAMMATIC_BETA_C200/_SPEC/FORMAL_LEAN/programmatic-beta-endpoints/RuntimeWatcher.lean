import RuntimeEndpoint

namespace Anechoic.Programmatic.RuntimeWatcher

open FormalSpec RuntimeEndpoint

structure Request where
  scope : RuntimeScope
  roots : List String

structure Subscription where
  scope : RuntimeScope
  watcher_id : String
  roots : List String
  deriving DecidableEq

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component (displayName .anechoicLoader), .component (displayName .implementationLoader)]
  input := .call "attach_shared_watcher" Request
  output := Reply Subscription
  typed_errors := typed_errors Subscription
  side_effects := .none
  owner_effect := .attach_existing_watcher

def solution_type (contract : RuntimeEndpoint.Contract) : Type :=
  ServingRegistry → RuntimeState → Api.Caller → String → contract.input.parameters → contract.output

private def loader_for (caller : Api.Caller) : Option Loader :=
  if caller == .component (displayName .anechoicLoader) then some .anechoic
  else if caller == .component (displayName .implementationLoader) then some .implementation
  else none

def subscribe_admitted_watcher (registry : ServingRegistry) (state : RuntimeState)
    (caller : Api.Caller) (trace : String) (request : Request) : Reply Subscription := do
  let some caller_loader := loader_for caller | throw (.invalid_input "Caller is not a Loader")
  if !ownsServingProject registry request.scope || state.config.map BootInput.scope != some request.scope then
    throw (.invalid_input "Invalid Project watcher scope")
  let some watcher := state.watcher | throw (.internal_error .watcher_unavailable trace)
  if state.stage != .anechoicRunning || watcher.scope != request.scope || watcher.id.trimAscii.isEmpty then
    throw (.internal_error .watcher_unavailable trace)
  match attachWatcher state request.scope caller_loader request.roots with
  | some id => pure ⟨request.scope, id, request.roots⟩
  | none => throw (.invalid_input "Roots are outside the Loader subscription")

end Anechoic.Programmatic.RuntimeWatcher
