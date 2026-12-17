import RuntimeEndpoint
import FormalProcessing
import FormalAttemptHistory
import PipelineDataFlow

namespace Anechoic.Programmatic.RuntimeFormalDispatch

open FormalSpec RuntimeEndpoint
open Endpoint (FormalKind FormalTrigger formalBuilderOrder)

structure Request where
  scope : RuntimeScope
  kind : FormalKind
  deriving DecidableEq

structure IssuedTrigger where
  request : Request
  attempt_id : Nat
  deriving DecidableEq

structure Queue where
  scope : RuntimeScope
  pending : List FormalKind := []
  in_flight : Option IssuedTrigger := none
  next_id : Nat := 1

def enqueue_discovered_triggers (queue : Queue) (triggers : List FormalTrigger) : Option Queue :=
  if triggers.all (·.project == queue.scope.project) then
    let pending := queue.pending ++ triggers.map (·.kind)
    some { queue with pending := formalBuilderOrder.filter pending.contains }
  else none

/-- Only the selected builder can provide its durable attempt witness.
    The witness does not attest commit of the build output. -/
inductive Handoff where
  | accepted (witness : FormalStartWitness)
  | refused_before_start
  | unknown

structure DispatchReply where
  queue : Queue
  result : Reply IssuedTrigger

def access : Api.Access where
  calls := [⟨"C213", "build_model"⟩, ⟨"C214", "compileStructure"⟩, ⟨"C215", "publishToBeGraph"⟩]

def builder : FormalKind → Component
  | .model => .projectModel
  | .structureIdentity => .projectStructure
  | .architecture => .architecture

private def dispatch_errors : Api.TypedErrorOutput DispatchReply where
  Cause := Queue × CallError Fault
  mapping := {
    encode := fun (queue, error) => ⟨queue, .error error⟩
    decode := fun reply => match reply.result with
      | .error cause => some (reply.queue, cause)
      | .ok _ => none
    preserves_cause := fun (_, _) => rfl }
  witness := (⟨⟨"project", "runtime", "instance"⟩, [], none, 1⟩, .invalid_input "Invalid trigger")

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component (displayName .engineRuntime)]
  input := .call "dispatch_processor" Request
  output := DispatchReply
  typed_errors := dispatch_errors
  side_effects := .none
  delegated_effects := (Endpoint.canonOutputs .projectModel ++ Endpoint.canonOutputs .projectStructure ++
    Endpoint.canonOutputs .architecture ++ Endpoint.canonRecords).map Api.DeclaredEffect.write_db
  owner_effect := .dispatch_formal_trigger

def solution_type (contract : RuntimeEndpoint.Contract access) : Type :=
  RuntimeState → Queue → (Component → IssuedTrigger → Handoff) → String →
    contract.input.parameters → contract.output

private def admits_dispatch (state : RuntimeState) (queue : Queue) (request : Request) : Bool :=
  request.scope == queue.scope && state.foregroundReadyFor request.scope &&
    queue.in_flight.isNone && queue.pending.head? == some request.kind &&
    queue.next_id > 0 && queue.next_id <= 18446744073709551615

private def matches_owner (boot : BootInput) (issued : IssuedTrigger) (witness : FormalStartWitness) : Bool :=
  witness.invocation.id == issued.attempt_id && witness.invocation.scope == issued.request.scope &&
    witness.invocation.trigger == .inputChange &&
    witness.owner == builder issued.request.kind && witness.invocation.basis.project == boot.scope.project &&
    confirmsFormalStart boot witness.invocation witness

private def handoff_trigger (queue : Queue) (boot : BootInput) (request : Request)
    (handoff : Component → IssuedTrigger → Handoff) (trace : String) : DispatchReply :=
  let issued := ⟨request, queue.next_id⟩
  let consumed := { queue with pending := queue.pending.drop 1, next_id := queue.next_id + 1 }
  let waiting := { consumed with in_flight := some issued }
  let unknown := DispatchReply.mk waiting (.error (.internal_error (.builder_dispatch_unknown issued.attempt_id) trace))
  match handoff (builder request.kind) issued with
  | .accepted witness => if matches_owner boot issued witness then ⟨waiting, .ok issued⟩ else unknown
  | .refused_before_start =>
    ⟨consumed, .error (.internal_error (.builder_dispatch_refused issued.attempt_id) trace)⟩
  | .unknown => unknown

def dispatch_owned_trigger (state : RuntimeState) (queue : Queue)
    (handoff : Component → IssuedTrigger → Handoff) (trace : String) (request : Request) : DispatchReply :=
  match state.config with
  | some boot =>
    if admits_dispatch state queue request then handoff_trigger queue boot request handoff trace
    else ⟨queue, .error (.invalid_input "Trigger is not dispatchable for this Project")⟩
  | none => ⟨queue, .error (.invalid_input "Invalid Project scope")⟩

structure OwnerSettlement where
  issued : IssuedTrigger
  owner : Component
  outcome : Attempt

def settle_owned_trigger (queue : Queue) (settled : OwnerSettlement) : Option Queue := do
  let current ← queue.in_flight
  if current != settled.issued || settled.owner != builder current.request.kind then none
  else match settled.outcome with
    | .committed | .failed _ => some { queue with in_flight := none }
    | .pending | .unknown _ => none

end Anechoic.Programmatic.RuntimeFormalDispatch
