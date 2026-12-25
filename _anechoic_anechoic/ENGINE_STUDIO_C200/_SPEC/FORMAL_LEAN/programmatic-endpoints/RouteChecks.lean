import SchemaChecks

namespace Anechoic.Programmatic.Endpoint

example : allEndpoints.all validDelegation = true := by decide

example :
    ((allEndpoints.filter (fun spec => permitsPrincipal spec (.component .dbServer))).map
      (fun spec => (spec.owner, spec.name))) == [(.projectModel, "build_model")] := by decide

example : permitsComponentEdge .mcp .dbServer "execute_query" = false := by decide
example : permitsComponentEdge .mcp .apiBackend "discover_tool_metadata" = false := by decide
example : permitsComponentEdge .iweConsole .workbench "query_run" = false := by decide
example : permitsComponentEdge .dbAdapter .dbServer "execute_query" = true := by decide
example : permitsComponentEdge .dbAdapter .processors "prepare_schema" = false := by decide
example : permitsComponentEdge .engineRuntime .dbAdapter "provision_database" = true := by decide
example : permitsComponentEdge .engineRuntime .dbAdapter "write_sql" = true := by decide
example : permitsComponentEdge .processors .projectModel "compileModelAndTemplates" = false := by decide
example : permitsComponentEdge .anechoicLoader .engineRuntime "attach_shared_watcher" = true := by decide
example : metadataOnly tool_catalog = true := by decide
example : metadataOnly discover_tool_metadata = true := by decide
example : metadataOnly start_project = false := by decide

example : validDelegation { execute_query with callers := [.component .mcp] } = false := by decide
example : validDelegation
    { atom_lifecycle_create_update_atom with cases := [success [.database]] } = false := by decide

example : validDelegation { tool_catalog with cases := [success [.database]] } = false := by decide

example : conforms 32 proposedFileEffects
    (.array [.object [("path", .text "ref"), ("operation", .text "remove"), ("sha256", .nullValue)]]) =
    false := by decide

example : conforms 32 observedFileEffects
    (.array [.object [("path", .text "ref"), ("operation", .text "remove"), ("sha256", .nullValue)]]) =
    true := by decide

end Anechoic.Programmatic.Endpoint
