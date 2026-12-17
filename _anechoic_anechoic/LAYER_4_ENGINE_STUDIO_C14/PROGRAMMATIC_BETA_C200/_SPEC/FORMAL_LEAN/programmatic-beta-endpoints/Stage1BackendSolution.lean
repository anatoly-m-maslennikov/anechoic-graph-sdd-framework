import Stage1ToolFrontier
import AtomLifecycleContract
import C201

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec

inductive GatewayFailure where
  | catalog_unavailable
  | route_unavailable
  | owner_unavailable
  | outcome_unknown (exchange_id : String)
  | transport_unavailable
  | health_unavailable

abbrev GatewayReply (Value : Type) := Except (CallError GatewayFailure) Value

def gateway_errors (Value : Type) : Api.TypedErrorOutput (GatewayReply Value) where
  Cause := CallError GatewayFailure
  mapping := {
    encode := Except.error
    decode := fun reply => match reply with | .error error => some error | .ok _ => none
    preserves_cause := fun _ => rfl }
  witness := .invalid_input "Invalid request"

structure CatalogRequest where
  project_root : Option String
  instance_id : String

structure InvokeRequest where
  target : CatalogRequest
  request : RequestedTool

abbrev Catalog := ProjectReceipt × List FormalToolDescriptor

structure BackendContext where
  runtime : RuntimeState
  access : PublicAccess
  registry : ScopedToolRegistry

inductive OwnerObservation where
  | not_dispatched
  | terminal_unavailable
  | received (response : ReceivedOwnerReply) (evidence : LifecycleEvidence)

-- A forwarded owner error remains the terminal outcome. The Backend does not turn it into success.
inductive InvocationReply where
  | terminal (response : ReceivedOwnerReply)
  | failed (error : CallError GatewayFailure)

def invocation_errors : Api.TypedErrorOutput InvocationReply where
  Cause := Sum (CallError GatewayFailure) { response : ReceivedOwnerReply // replyKind response.reply ≠ .succeeded }
  mapping := {
    encode := fun
      | .inl error => .failed error
      | .inr owner => .terminal owner.val
    decode := fun
      | .failed error => some (.inl error)
      | .terminal response =>
        if failed : replyKind response.reply ≠ .succeeded then some (.inr ⟨response, failed⟩) else none
    preserves_cause := by
      intro cause
      cases cause with
      | inl error => rfl
      | inr owner =>
        rcases owner with ⟨response, failed⟩
        simp [failed] }
  witness := .inl (.invalid_input "Invalid invocation")

def backend_access : Api.Access where
  calls := ⟨"C201", "project_readiness"⟩ :: lifecycle_tool_names.map (fun name => ⟨"C218", name⟩)

def readiness_call : Api.CallDeclaration where
  target := ⟨"C201", "project_readiness"⟩
  request := RuntimeScope
  reply := RuntimeReadiness.ReadinessReply

def lifecycle_owner_calls : List Api.CallDeclaration :=
  [AtomLifecycle.Contract.atom_lifecycle_create_update_atom, AtomLifecycle.Contract.atom_lifecycle_change_atom_status]
    |>.map fun owner => {
      target := ⟨"C218", owner.input.endpoint⟩
      request := owner.input.parameters
      reply := owner.output }

def backend_tool_callers : Api.CallerRule :=
  .only [.component "C207", .external "agent", .external "operator"]

def backend_principal : Principal → Api.Caller
  | .component .mcp => .component "C207"
  | .component component => .component (displayName component)
  | .agent => .external "agent"
  | .operator => .external "operator"
  | .build => .external "build"

def backend_catalog_contract : Api.HttpContract backend_access where
  method := "GET"
  path := "/"
  caller := backend_tool_callers
  input := .call "tool_catalog" CatalogRequest
  output := GatewayReply Catalog
  typed_errors := gateway_errors Catalog
  side_effects := .none

def backend_invoke_contract : Api.HttpContract backend_access where
  method := "POST"
  path := "/"
  caller := backend_tool_callers
  input := .call "invoke_tool" InvokeRequest
  output := InvocationReply
  typed_errors := invocation_errors
  side_effects := .none
  calls := readiness_call :: lifecycle_owner_calls
  delegated_effects := [.write_files]

def admits_target (access : PublicAccess) (target : CatalogRequest) : Bool :=
  backend_tool_callers.permits (backend_principal access.caller) &&
    !target.instance_id.trimAscii.isEmpty && access.instanceId == target.instance_id &&
    target.project_root == access.root

def dispatch_lifecycle (target : SelectedTool) (dispatch : SelectedTool → OwnerObservation)
    (trace : String) : InvocationReply :=
  let unknown := InvocationReply.failed (.internal_error (.outcome_unknown target.request.exchangeId) trace)
  match dispatch target with
  | .not_dispatched => .failed (.internal_error .owner_unavailable trace)
  | .terminal_unavailable => unknown
  | .received response evidence =>
    match settle_lifecycle_tool target response evidence with
    | some accepted => .terminal accepted
    | none => unknown

end Anechoic.Programmatic.Endpoint.Stage1
