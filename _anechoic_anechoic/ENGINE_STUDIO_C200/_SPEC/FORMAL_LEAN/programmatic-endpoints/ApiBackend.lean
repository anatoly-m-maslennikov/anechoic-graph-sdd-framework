import StudioShapes

namespace Anechoic.Programmatic.Endpoint

def projectRootField : String × Shape := ("project_root", .text)

def instanceField : String × Shape := ("instance_id", .text)

/-- Public transport cases. The selected owner defines the operation's effects. -/
def routedCases : List OutcomeCase :=
  [success, failure [.invalidBasis, .missing, .conflict, .sourceRead, .validation, .sql, .io, .cleanup, .delivery],
   partialResult [.sql, .io, .conflict, .cleanup, .delivery, .outcomeUnknown] [.result], uncertainty]

def tool_catalog : Contract :=
  contract .apiBackend "tool_catalog" .serveToolCatalog (.http "GET" "/") [.component .mcp, .component .iweConsole, .agent, .operator]
    { required := [instanceField], optional := [projectRootField] }
    (.record [("result", .record [("tools", .array toolDescriptor)] []), ("project", projectReceipt)] [])
    [success, failure [.invalidBasis, .missing, .io]]

def invoke_tool : Contract :=
  contract .apiBackend "invoke_tool" .dispatchHttp (.http "POST" "/") [.component .mcp, .component .iweConsole, .agent, .operator]
    { required := instanceField :: invocationFields, optional := [projectRootField] } publicResult routedCases

def project_selection : Contract :=
  contract .apiBackend "project_selection" .dispatchHttp (.http "POST" "/selection") [.component .mcp, .component .iweConsole, .operator]
    { optional := [projectRootField] } (.record [("scope", .record scopeFields []), ("project", projectReceipt)] [])
    [success, failure [.missing, .invalidBasis]]

/-- Liveness of the HTTP transport. Engine Runtime reports Project readiness. -/
def health : Contract :=
  contract .apiBackend "health" .dispatchHttp (.http "GET" "/health")
    [.component .engineRuntime, .component .mcp, .component .iweConsole, .operator]
    {} (.record [("ready", .boolean)] []) [success, failure [.io]]

def discover_tool_metadata : Contract :=
  contract .apiBackend "discover_tool_metadata" .discoverToolMetadata .internal [.component .engineRuntime]
    { required := [("project_root", .text), ("manifest_sha256", .text)] }
    (.record [("tools", .array toolDescriptor), ("warnings", strings)] [])
    [success, failure [.invalidBasis, .sourceRead]]

def export_openapi : Contract :=
  contract .apiBackend "export_openapi" .exportOpenApi .build [.build]
    { required := [("tool_registry_sha256", .text), ("framework_version", .text)] }
    (.record [("openapi_document", .text)] []) [success [.exportArtifact], failure [.validation]]

def route_workbench : Contract :=
  contract .apiBackend "route_workbench" .dispatchHttp (.http "POST" "/anechoic/{project_name}/api/interface") [.component .mcp, .component .iweConsole, .operator]
    { required := [("project_name", .text), instanceField, ("operation", .text), ("arguments", .dictionary .json)],
      optional := [projectRootField] } publicResult routedCases

def apiBackendEndpoints : List Contract :=
  [tool_catalog, invoke_tool, project_selection, health, discover_tool_metadata, export_openapi, route_workbench]

end Anechoic.Programmatic.Endpoint
