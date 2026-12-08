import SchemaChecks
import CurrentBindings

namespace Anechoic.Programmatic.Endpoint

def workbenchEndpointsFor (name : String) (args : Value) : List String :=
  (workbenchEndpoints.filter (fun entry =>
    match entry.route with
    | .workbench operation _ => name == operation && conforms 32 (inputShape entry.input) args
    | _ => false)).map (·.name)

def queryArgs : List (String × Value) := [("sql", .text "SELECT 1")]
def namedViewArgs : List (String × Value) := [("workspace_id", .text "work"), ("view_id", .text "view")]

example : (entriesOfGroup .queries).map (·.name) =
    ["query_run", "query_run_saved", "query_page", "query_check", "query_schema", "query_rebuild",
     "workbench_status", "iwe_console_status", "iwe_console_atom_document", "view_check", "view_fetch",
     "view_run", "view_run_saved"] := by decide

example : (entriesOfGroup .workspaces).map (·.name) =
    ["workspace_open", "workspace_list", "workspace_get", "view_create", "view_duplicate", "view_list",
     "view_get", "view_update", "view_focus", "view_rename", "view_remove"] := by decide

example : (entriesOfGroup .savedSql).map (·.name) =
    ["view_save_sql", "query_load", "query_saved_list", "view_save_existing"] := by decide

example : (entriesOfGroup .queryLogs).map (·.name) = ["query_log_list", "query_log_get"] := by decide

example : workbenchEndpointsFor "query_run" (.object queryArgs) = ["query_run"] := by decide

example : workbenchEndpointsFor "query_run" (.object (queryArgs ++ [("save", .boolean true)]))
    = ["query_run_saved"] := by decide

example : workbenchEndpointsFor "query_run" (.object (queryArgs ++ [("name", .text "label")]))
    = [] := by decide

example : workbenchEndpointsFor "view_run" (.object (namedViewArgs ++ [("save", .boolean false)]))
    = ["view_run"] := by decide

example : workbenchEndpointsFor "view_run" (.object (namedViewArgs ++ [("save", .boolean true)]))
    = ["view_run_saved"] := by decide

example : workbenchEndpointsFor "view_save" (.object queryArgs) = ["view_save_sql"] := by decide

example : workbenchEndpointsFor "view_save" (.object namedViewArgs) = ["view_save_existing"] := by decide

example : workbenchEndpointsFor "view_save" (.object (queryArgs ++ namedViewArgs)) = [] := by decide

example : workbenchEndpointsFor "view_save_existing" (.object namedViewArgs) = [] := by decide

example : workbenchEndpointsFor "query_page" (.object [("query_id", .text "result")])
    = ["query_page"] := by decide

example : workbenchEndpointsFor "query_page" (.object (queryArgs ++ [("query_id", .text "result")]))
    = [] := by decide

example : workbenchEndpointsFor "view_fetch" (.object (namedViewArgs ++ [("query_id", .text "result")]))
    = [] := by decide

example : workbenchEndpointsFor "query_check" (.object (queryArgs ++ [("save", .boolean true)]))
    = [] := by decide

example : workbenchEndpointsFor "view_check" (.object (namedViewArgs ++ queryArgs)) = [] := by decide

end Anechoic.Programmatic.Endpoint
