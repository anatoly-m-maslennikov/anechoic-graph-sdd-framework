import Stage1BackendEndpoints

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec

structure McpContext where
  project_folder : String
  session_id : String
  deriving DecidableEq

structure McpBackendTarget where
  project_folder : String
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

inductive BackendObservation (Reply : Type) where
  | not_dispatched
  | terminal_unavailable
  | received (receipt : CorrelatedReply Reply)

def McpContext.valid (context : McpContext) : Bool :=
  !context.project_folder.trimAscii.isEmpty && !context.session_id.trimAscii.isEmpty

def CorrelatedReply.matches {Payload : Type} (receipt : CorrelatedReply Payload) (context : McpContext) (exchange_id : String) : Bool :=
  receipt.context == context && receipt.exchange_id == exchange_id

def McpBackendTarget.matches (target : McpBackendTarget) (context : McpContext) : Bool :=
  target.project_folder == context.project_folder &&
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
  else match read target.catalog_request with
    | .received receipt =>
      if receipt.matches context exchange_id then receipt.reply.map Prod.snd
      else .error (.internal_error .catalog_unavailable trace)
    | .terminal_unavailable | .not_dispatched => .error (.internal_error .catalog_unavailable trace)

def forward_invocation (target : McpBackendTarget) (request : McpRequest) (exchange_id trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  if !request.context.valid || exchange_id.trimAscii.isEmpty || !lifecycle_tool_names.contains request.name then
    .failed (.invalid_input "Invalid MCP lifecycle invocation")
  else if !target.matches request.context then .failed (.invalid_input "Invalid Project target")
  else match send (to_backend_invocation target request exchange_id) with
    | .received receipt =>
      if receipt.matches request.context exchange_id then receipt.reply
      else .failed (.internal_error (.outcome_unknown exchange_id) trace)
    | .terminal_unavailable => .failed (.internal_error (.outcome_unknown exchange_id) trace)
    | .not_dispatched => .failed (.internal_error .transport_unavailable trace)

end Anechoic.Programmatic.Endpoint.Stage1
