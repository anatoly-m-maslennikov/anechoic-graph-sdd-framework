import ApiBackend

namespace Anechoic.Programmatic.Endpoint

def codexHookContext : List (String × Shape) :=
  [("project_folder", .text), ("session_id", .text)]

def mcp_list_tools : Contract :=
  contract .mcp "mcp_list_tools" .serveMcp (.mcp "tools/list") [.agent]
    { required := codexHookContext } (.record [("tools", .array toolDescriptor)] [])
    [success, failure [.invalidBasis, .missing, .io]]

def mcp_call_tool : Contract :=
  contract .mcp "mcp_call_tool" .serveMcp (.mcp "tools/call") [.agent]
    { required := codexHookContext ++ [("name", .text), ("arguments", .dictionary .json)] }
    publicResult routedCases

def mcp_health : Contract :=
  contract .mcp "health" .serveMcp .internal [.component .engineRuntime]
    {} (.record [("ready", .boolean)] []) [success, failure [.io]]

def mcpEndpoints : List Contract := [mcp_list_tools, mcp_call_tool, mcp_health]

end Anechoic.Programmatic.Endpoint
