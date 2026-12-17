import Stage1BackendSolution

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec

def backend_health_contract : Api.HttpContract backend_access where
  method := "GET"
  path := "/health"
  caller := .only [.component "C201", .component "C207", .external "operator"]
  input := .call "health"
  output := GatewayReply Bool
  typed_errors := gateway_errors Bool
  side_effects := .none

def catalog_type (contract : Api.HttpContract backend_access) : Type :=
  BackendContext → contract.input.parameters → String → contract.output

def invoke_type (contract : Api.HttpContract backend_access) : Type :=
  BackendContext → contract.input.parameters → EndpointGrant →
    (SelectedTool → OwnerObservation) → String → contract.output

def backend_health_type (contract : Api.HttpContract backend_access) : Type :=
  contract.input.parameters → Option Bool → String → contract.output

def read_lifecycle_catalog (context : BackendContext) (target : CatalogRequest)
    (trace : String) : GatewayReply Catalog :=
  if !admits_target context.access target then .error (.invalid_input "Invalid Project target")
  else match lifecycle_catalog context.access context.registry with
    | some catalog => .ok catalog
    | none => .error (.internal_error .catalog_unavailable trace)

def valid_lifecycle_input (request : RequestedTool) : Bool :=
  [atom_lifecycle_create_update_atom, atom_lifecycle_change_atom_status].any fun endpoint =>
    endpoint.name == request.name &&
      acceptsRequest (endpointContract endpoint) (normalizedLifecycleInput request.arguments)

def backend_project_ready (context : BackendContext) : Bool :=
  let bound := context.access.binding.scope
  match RuntimeReadiness.read_admitted_state context.runtime ⟨bound.project, bound.runtime, bound.instanceId⟩ with
  | .ok report => report.ready
  | .error _ => false

def invoke_lifecycle_owner (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (dispatch : SelectedTool → OwnerObservation) (trace : String) : InvocationReply :=
  if !admits_target context.access input.target || input.request.exchangeId.trimAscii.isEmpty ||
    !valid_lifecycle_input input.request then .failed (.invalid_input "Invalid lifecycle invocation")
  else if !backend_project_ready context then .failed (.internal_error .route_unavailable trace)
  else match select_lifecycle_tool context.runtime context.access context.registry input.request delegation with
    | some target => dispatch_lifecycle target dispatch trace
    | none => .failed (.internal_error .route_unavailable trace)

def read_transport_health (observed : Option Bool) (trace : String) : GatewayReply Bool :=
  match observed with
  | some ready => .ok ready
  | none => .error (.internal_error .health_unavailable trace)

end Anechoic.Programmatic.Endpoint.Stage1
