import Stage1McpSolution

namespace FormalSpec.Api

structure McpContract (access : Access) extends ApcContract access where
  method : String

end FormalSpec.Api

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec

def mcp_access : Api.Access where
  calls := [⟨"C206", backend_catalog_contract.input.endpoint⟩, ⟨"C206", backend_invoke_contract.input.endpoint⟩]

def mcp_catalog_contract : Api.McpContract mcp_access where
  method := "tools/list"
  caller := .only [.external "agent"]
  input := .call "mcp_list_tools" McpContext
  output := GatewayReply (List FormalToolDescriptor)
  typed_errors := gateway_errors (List FormalToolDescriptor)
  side_effects := .none
  calls := [{ target := ⟨"C206", backend_catalog_contract.input.endpoint⟩,
              request := CatalogRequest, reply := GatewayReply Catalog }]

def mcp_invoke_contract : Api.McpContract mcp_access where
  method := "tools/call"
  caller := .only [.external "agent"]
  input := .call "mcp_call_tool" McpRequest
  output := InvocationReply
  typed_errors := invocation_errors
  side_effects := .none
  calls := [{ target := ⟨"C206", backend_invoke_contract.input.endpoint⟩,
              request := InvokeRequest, reply := InvocationReply }]
  delegated_effects := [.write_files]

def mcp_health_contract (binding : Api.IpcBinding) : Api.IpcContract mcp_access where
  binding := binding
  call_scope := .process
  caller := .only [.component "C201"]
  input := .call "health"
  output := GatewayReply Bool
  typed_errors := gateway_errors Bool
  side_effects := .none

def mcp_catalog_type (contract : Api.McpContract mcp_access) : Type :=
  McpBackendTarget → contract.input.parameters → String → String →
    (CatalogRequest → BackendObservation (GatewayReply Catalog)) → contract.output

def mcp_invoke_type (contract : Api.McpContract mcp_access) : Type :=
  McpBackendTarget → contract.input.parameters → String → String →
    (InvokeRequest → BackendObservation InvocationReply) → contract.output

def mcp_health_type (contract : Api.IpcContract mcp_access) : Type :=
  contract.input.parameters → Option Bool → String → contract.output

end Anechoic.Programmatic.Endpoint.Stage1
