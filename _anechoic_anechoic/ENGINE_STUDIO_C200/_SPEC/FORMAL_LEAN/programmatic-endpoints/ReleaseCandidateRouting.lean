import Stage1BackendEndpoints
import ReleaseQueryHandoff

/-! Candidate routing only. Do not widen the Active Stage 1 frontier here. -/
namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec

def requiredNames : List String := lifecycle_tool_names ++ [queryRun.name]

def admitsTool (tool : RegistryTool) : Bool :=
  admits_tool tool ||
    (tool.publicName == queryRun.name && tool.provider == .workbench && tool.endpoints == [queryRun.name])

def scopedRegistry (registry : ScopedToolRegistry) : ScopedToolRegistry :=
  { registry with tools := registry.tools.filter admitsTool }

def complete (tools : List FormalToolDescriptor) : Bool :=
  let lifecycle := tools.filter fun tool => lifecycle_tool_names.contains tool.name
  let queries := tools.filter fun tool => tool.name == queryRun.name
  complete_lifecycle_catalog lifecycle && tools.length == requiredNames.length &&
    match queries with
    | [tool] => match tool.variants with
      | [variant] => variant.provider == .workbench && variant.endpoint == queryRun.name
      | _ => false
    | _ => false

private def inlineCatalog (tool : FormalToolDescriptor) : FormalToolDescriptor :=
  if tool.name == queryRun.name then
    { tool with variants := [⟨.workbench, queryRun.name, ReleaseQuery.admittedQuery.input,
      ReleaseQuery.admittedQuery.output⟩] }
  else tool

def readCatalog (context : BackendContext) (target : CatalogRequest) (trace : String) : GatewayReply Catalog :=
  if !admits_target context.access target then .error (.invalid_input "Invalid Project target")
  else if !backend_project_ready context then .error (.internal_error .route_unavailable trace)
  else match admittedCatalogFor context.access (scopedRegistry context.registry) with
    | some (project, tools) =>
      if complete tools then .ok (project, tools.map inlineCatalog)
      else .error (.internal_error .catalog_unavailable trace)
    | none => .error (.internal_error .catalog_unavailable trace)

def selectQuery (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant) : Option SelectedTool := do
  if !admits_target context.access input.target || !backend_project_ready context ||
    input.request.name != queryRun.name || input.request.exchangeId.trimAscii.isEmpty then none
  else
    let selected ← selectAdmittedTool context.runtime context.access (scopedRegistry context.registry)
      .canonical input.request delegation
    if selected.owner.owner == ReleaseQuery.admittedQuery.owner &&
        selected.owner.name == ReleaseQuery.admittedQuery.name &&
        acceptsRequest ReleaseQuery.admittedQuery selected.request.arguments then some selected else none

structure QueryOwnerEnvelope where
  provider : Component
  endpoint : String
  project : ProjectReceipt
  scope : Scope
  exchange : String
  result : ReleaseQuery.TypedReply

def checkQueryEnvelope (target : SelectedTool) (pinned : WorkbenchRunBasis)
    (envelope : QueryOwnerEnvelope) : Option InvocationReply := do
  if pinned.scope != target.binding.scope ||
      pinned.run != target.request.exchangeId || pinned.dataPin.isEmpty ||
      envelope.scope != target.binding.scope || envelope.exchange != target.request.exchangeId ||
      envelope.project != target.binding.receipt || envelope.provider != target.owner.owner ||
      envelope.endpoint != target.owner.name then none
  else if admitted : acceptsRequest ReleaseQuery.admittedQuery target.request.arguments then
    let request : ReleaseQuery.QueryRequest :=
      ⟨target.binding.scope, target.request.exchangeId, ⟨target.request.arguments, admitted⟩⟩
    match envelope.result with
    | .error (.invalid_input message) => some (.failed (.invalid_input message))
    | .error (.internal_error .route_unavailable trace) =>
      some (.failed (.internal_error .route_unavailable trace))
    | .error (.internal_error (.outcome_unknown exchange) trace) =>
      if exchange == request.exchange then some (.failed (.internal_error (.outcome_unknown exchange) trace)) else none
    | .error _ => none
    | .ok result =>
      if !ReleaseQuery.correlates request result then none
      else (validateOwnerReply target ⟨envelope.provider, envelope.endpoint, result.exchange,
        envelope.project, result.reply.val⟩).map .terminal
  else none

def forwardQuery (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (pinned : WorkbenchRunBasis) (dispatch : SelectedTool → Api.ForwardObservation QueryOwnerEnvelope)
    (trace : String) : InvocationReply :=
  match selectQuery context input delegation with
  | none => .failed (.internal_error .route_unavailable trace)
  | some target =>
    if pinned.scope != target.binding.scope || pinned.run != target.request.exchangeId || pinned.dataPin.isEmpty then
      .failed (.internal_error .route_unavailable trace)
    else (dispatch target).deliver (checkQueryEnvelope target pinned)
      (.failed (.internal_error .owner_unavailable trace))
      (.failed (.internal_error (.outcome_unknown target.request.exchangeId) trace))

#guard (publicTools.filter admitsTool).length == 3
#guard requiredNames.all (fun name => (publicTools.filter admitsTool).any (fun tool => tool.publicName == name))
#guard !admitsTool ⟨queryPage.name, .workbench, [queryPage.name], none⟩
#guard !admitsTool ⟨queryRun.name, .atomLifecycle, [queryRun.name], none⟩
#guard !admitsTool ⟨queryRun.name, .workbench, [queryRun.name, queryPage.name], none⟩

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
