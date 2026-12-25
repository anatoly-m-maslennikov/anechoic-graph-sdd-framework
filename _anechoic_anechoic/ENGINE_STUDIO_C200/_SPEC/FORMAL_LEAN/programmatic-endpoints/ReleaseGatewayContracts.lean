import ReleaseCandidateGateway
import Stage1McpContracts

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec.Api

def releaseMcpCatalog := mcp_catalog_contract

def releaseMcpInvoke : McpContract mcp_access :=
  mcp_invoke_contract

example : mcp_catalog_type releaseMcpCatalog := listTools
example : mcp_invoke_type releaseMcpInvoke := callTool

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
