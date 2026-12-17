import EndpointContracts
import RuntimeEntries

namespace Anechoic.Programmatic.RuntimeReadiness

open FormalSpec

structure Readiness where
  scope : RuntimeScope
  manifest : String
  foreground : Option ForegroundReceipt
  archive_complete : Bool
  implementation_running : Bool

def Readiness.ready (reply : Readiness) : Bool := reply.foreground.isSome

abbrev ReadinessReply := Except (CallError Api.Failure) Readiness

def access : Api.Access := {}

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component (displayName .apiBackend)]
  input := .call "project_readiness" RuntimeScope
  output := ReadinessReply
  typed_errors := {
    Cause := CallError Api.Failure
    mapping := ⟨Except.error, (fun reply => match reply with | .error cause => some cause | _ => none), fun _ => rfl⟩
    witness := .invalid_input "Invalid Project scope" }
  side_effects := .none

def solution_type (contract : Api.IpcContract access) : Type :=
  RuntimeState → contract.input.parameters → contract.output

def read_admitted_state (state : RuntimeState) (scope : RuntimeScope) : ReadinessReply :=
  match state.config with
  | some boot =>
    if scope == boot.scope then
      .ok ⟨scope, boot.manifest, state.foreground.filter state.matchesForeground,
        state.archiveComplete, state.implementationRunning⟩
    else .error (.invalid_input "Invalid Project scope")
  | none => .error (.invalid_input "Invalid Project scope")

end Anechoic.Programmatic.RuntimeReadiness
