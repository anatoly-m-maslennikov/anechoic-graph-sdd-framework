import ReleaseBackendContracts
import Stage1McpSolution

/-! Proposed release solutions over the existing MCP and Backend envelopes.
The Active endpoint definitions continue to use their existing Solutions. -/
namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec

def listTools (target : McpBackendTarget) (context : McpContext) (exchange trace : String)
    (read : CatalogRequest → BackendObservation (GatewayReply Catalog)) : GatewayReply (List FormalToolDescriptor) :=
  if !context.valid || exchange.trimAscii.isEmpty || !target.matches context then
    .error (.invalid_input "Invalid MCP Project target")
  else
    let unavailable : GatewayReply (List FormalToolDescriptor) :=
      .error (.internal_error .catalog_unavailable trace)
    (read target.catalog_request).deliver (fun receipt => (receipt.accept context exchange).map fun reply => do
      let (_, tools) ← reply
      if complete tools then .ok tools else unavailable) unavailable unavailable

def callTool (target : McpBackendTarget) (request : McpRequest) (exchange trace : String)
    (send : InvokeRequest → BackendObservation InvocationReply) : InvocationReply :=
  if !request.context.valid || exchange.trimAscii.isEmpty || !target.matches request.context ||
      !requiredNames.contains request.name then .failed (.invalid_input "Invalid MCP release invocation")
  else
    (send (to_backend_invocation target request exchange)).deliver
      (fun receipt => receipt.accept request.context exchange)
      (.failed (.internal_error .transport_unavailable trace))
      (.failed (.internal_error (.outcome_unknown exchange) trace))

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
