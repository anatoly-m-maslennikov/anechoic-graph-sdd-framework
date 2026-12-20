import Stage1BackendEndpoints

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec

structure McpContext where
  project_folder : String
  session_id : String
  deriving DecidableEq

structure McpBackendTarget where
  catalog_request : CatalogRequest
  public_base_url : Option String

structure McpRequest where
  context : McpContext
  name : String
  arguments : Value

structure CorrelatedReply (Reply : Type) where
  context : McpContext
  exchange_id : String
  reply : Reply

abbrev BackendObservation (Reply : Type) := Api.ForwardObservation (CorrelatedReply Reply)

def McpContext.valid (context : McpContext) : Bool :=
  !context.project_folder.trimAscii.isEmpty && !context.session_id.trimAscii.isEmpty

def CorrelatedReply.accept (receipt : CorrelatedReply Payload) (context : McpContext)
    (exchange_id : String) : Option Payload :=
  let observation : Api.ReplyObservation Payload := ⟨receipt.exchange_id, receipt.reply⟩
  observation.accept exchange_id (fun _ => receipt.context == context)

def McpBackendTarget.matches (target : McpBackendTarget) (context : McpContext) : Bool :=
  target.catalog_request.project_root == some context.project_folder &&
    !target.catalog_request.instance_id.trimAscii.isEmpty

def to_backend_invocation (target : McpBackendTarget) (request : McpRequest) (exchange_id : String) :
    InvokeRequest :=
  ⟨target.catalog_request,
    ⟨request.name, exchange_id, request.arguments, some request.context.session_id, target.public_base_url⟩⟩

def forward_catalog (target : McpBackendTarget) (context : McpContext) (exchange_id trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) :
    GatewayReply (List FormalToolDescriptor) :=
  if !context.valid || exchange_id.trimAscii.isEmpty then .error (.invalid_input "Invalid MCP context")
  else if !target.matches context then .error (.invalid_input "Invalid Project target")
  else
    let unavailable : GatewayReply (List FormalToolDescriptor) :=
      .error (.internal_error .catalog_unavailable trace)
    (read target.catalog_request).deliver
      (fun receipt => (receipt.accept context exchange_id).map fun reply => do
        let (_, tools) ← reply
        if complete_lifecycle_catalog tools then .ok tools else unavailable) unavailable unavailable

def forward_invocation (target : McpBackendTarget) (request : McpRequest) (exchange_id trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  if !request.context.valid || exchange_id.trimAscii.isEmpty || !lifecycle_tool_names.contains request.name then
    .failed (.invalid_input "Invalid MCP lifecycle invocation")
  else if !target.matches request.context then .failed (.invalid_input "Invalid Project target")
  else
    (send (to_backend_invocation target request exchange_id)).deliver
      (fun receipt => receipt.accept request.context exchange_id)
      (.failed (.internal_error .transport_unavailable trace))
      (.failed (.internal_error (.outcome_unknown exchange_id) trace))

end Anechoic.Programmatic.Endpoint.Stage1
