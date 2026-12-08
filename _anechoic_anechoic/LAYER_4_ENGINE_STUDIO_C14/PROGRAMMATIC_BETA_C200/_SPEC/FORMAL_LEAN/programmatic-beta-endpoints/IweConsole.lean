import ApiBackend

namespace Anechoic.Programmatic.Endpoint

def open_console : Contract :=
  contract .iweConsole "open_console" .renderConsole (.http "GET" "/anechoic/iwe-console/{project_name}") [.operator]
    { required := [("project_name", .text)] } (.record [("page", .text), ("workspace_id", nullable .text)] [])
    [success, failure [.missing]]

def select_workspace : Contract :=
  contract .iweConsole "select_workspace" .renderConsole .internal [.operator]
    { required := [("project_name", .text), ("session_id", .text)] }
    publicResult routedCases

def submit_workspace_action : Contract :=
  contract .iweConsole "submit_workspace_action" .renderConsole .internal [.operator]
    { required := [("project_name", .text), ("workspace_id", .text), ("operation", .text), ("arguments", .dictionary .json)] }
    publicResult routedCases

def iweConsoleEndpoints : List Contract := [open_console, select_workspace, submit_workspace_action]

end Anechoic.Programmatic.Endpoint
