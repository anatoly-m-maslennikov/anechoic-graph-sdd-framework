import ActiveEndpointSources
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint

#guard
  let tagged := fun owner name flow => activeEndpointSources.any fun source =>
    source.entry.key == ⟨owner, name⟩ && source.entry.flow == some flow
  tagged .engineRuntime "project_readiness" .service &&
    tagged .dbAdapter "provision_database" .runtime_start_stop &&
    tagged .dbServer "create_database" .runtime_start_stop &&
    tagged .dbServer "open_database" .service && tagged .dbServer "execute_query" .service

private def statusRequest : RequestedTool :=
  { modelRequest with name := "iwe_console_status", arguments := .object [] }

private def statusRegistry : ScopedToolRegistry :=
  { toolRegistry .iweConsole with tools := publicTools.filter (·.publicName == statusRequest.name) }

private def statusGrant : EndpointGrant := { rebuildGrant with endpoint := statusRequest.name }

example : (selectAdmittedTool servingProject (publicAccess .iweConsole "route_workbench") statusRegistry
    (.workbenchAction "console-project-a" "status") statusRequest statusGrant).isSome := by decide

example :
    let access := publicAccess .mcp "invoke_tool"
    let registry := { toolRegistry .mcp with tools := publicTools }
    let run := { modelRequest with name := "query_run", arguments := .object [("sql", .text "SELECT 1")] }
    let allowed := { rebuildGrant with endpoint := "query_run" }
    (selectAdmittedTool servingProject access registry .canonical run allowed).any (fun selected =>
      workbenchText selected.request.arguments "result_delivery" == some "inline" &&
      workbenchText selected.request.arguments "result_format" == some "json_matrix") ∧
    (selectAdmittedTool servingProject access registry .canonical
      { run with arguments := .object [("sql", .text "SELECT 1"), ("result_delivery", .text "file")] } allowed).isNone ∧
    (selectAdmittedTool servingProject access registry .canonical
      { run with arguments := .object [("sql", .text "SELECT 1"), ("save", .boolean true)] } allowed).isNone ∧
    (selectAdmittedTool servingProject access
      { registry with tools := [⟨"query_run", .workbench, ["query_run_saved"], none⟩] } .canonical
      run { allowed with endpoint := "query_run_saved" }).isNone := by decide

example :
    let prepared : PackagedToolRegistry := ⟨"programmatic-beta", publicTools⟩
    let scopedInput := { toolRegistry .mcp with tools := publicTools }
    let mcpNames := [queryRun.name, queryPage.name, atom_lifecycle_create_update_atom.name,
      atom_lifecycle_change_atom_status.name]
    let httpNames := (admittedOpenApi "framework" prepared).map (fun api => api.tools.map (·.name))
    let advertised := (admittedCatalogFor (publicAccess .mcp "tool_catalog") scopedInput).map
      (fun data => data.2.map (·.name))
    httpNames.any (fun names => names.contains workspaceOpen.name && names.contains viewRun.name) ∧
    advertised = httpNames.map (List.filter mcpNames.contains) ∧
    advertised.any (fun names => names.length == 4 && mcpNames.all names.contains) := by decide

example :
    let call := fun (caller : Component) (operation : String) (route : InvocationRoute) (target : Contract) =>
      let registry := { toolRegistry caller with tools := publicTools }
      let args := (witness 32 (inputShape target.input)).getD .nullValue
      selectAdmittedTool servingProject (publicAccess caller operation) registry route
        { modelRequest with name := target.name, arguments := args }
        { rebuildGrant with endpoint := target.name }
    let consoleOperations := [workspaceOpen, workspaceGet, viewUpdate, viewRun, viewFetch]
    consoleOperations.all (fun target =>
      (call .iweConsole "route_workbench" (.workbenchInterface "console-project-a") target).isSome &&
      (call .mcp "invoke_tool" .canonical target).isNone &&
      (call .mcp "route_workbench" (.workbenchInterface "console-project-a") target).isNone) = true := by decide

example :
    let workspace := fun views => Value.object [("workspace_id", .text "workspace"),
      ("active_view_id", .text "first"), ("views", .array views)]
    let first := Value.object [("id", .text "first")]
    admitsWorkspace (workspace [first]) = true ∧
    admitsWorkspace (workspace []) = false ∧
    admitsWorkspace (workspace [first, .object [("id", .text "second")]]) = false := by decide

example :
    let args := [("sql", Value.text "SELECT 1")]
    let run := endpointContract queryRun
    acceptsRequest run (.object args) ∧
    acceptsRequest run (.object (args ++ [("result_delivery", .text "inline"), ("result_format", .text "json_matrix")])) ∧
    !acceptsRequest run (.object (args ++ [("result_delivery", .text "file")])) ∧
    !acceptsRequest run (.object (args ++ [("result_delivery", .text "auto")])) ∧
    !acceptsRequest run (.object (args ++ [("result_format", .text "csv")])) ∧
    !acceptsRequest run (.object (args ++ [("result_format", .text "toon")])) := by decide

example :
    let page := endpointContract queryPage
    let run := endpointContract queryRun
    let view := endpointContract viewFetch
    [page, run, view].all (fun spec =>
      validContract spec && schemaWitnesses spec && coveredShapeCases spec &&
        !spec.cases.any (·.kind == .partiallySucceeded)) = true := by decide

example :
    let spec := endpointContract queryPage
    (witness 32 spec.output).any (fun reply =>
      match reply with
      | .object fields =>
        acceptsReply spec (.succeeded reply) &&
          !acceptsReply spec (.succeeded (.object ((fields.filter (·.1 != "rows")) ++ [("csv", .text "cells")])))
      | _ => false) = true := by decide

example :
    let tools := publicTools
    let source : PackagedToolRegistry := ⟨"programmatic-beta", tools⟩
    let scopedInput := { toolRegistry .mcp with tools := tools }
    let findInput := fun (catalog : List FormalToolDescriptor) =>
      (catalog.find? (·.name == queryRun.name)).bind (fun tool => tool.variants.head?.map (·.input))
    let parameters := [("sql", Value.text "SELECT 1")]
    let inlineOnly := fun input =>
      conforms 32 (inputShape input) (.object (parameters ++ [("result_delivery", .text "inline")])) &&
      !conforms 32 (inputShape input) (.object (parameters ++ [("result_delivery", .text "file")])) &&
      !conforms 32 (inputShape input) (.object (parameters ++ [("result_format", .text "csv")]))
    ((admittedOpenApi "framework" source).bind (findInput ∘ OpenApiBuildBasis.tools)).any inlineOnly ∧
    ((admittedCatalogFor (publicAccess .mcp "tool_catalog") scopedInput).bind (findInput ∘ Prod.snd)).any inlineOnly :=
      by decide

example :
    !isAdmittedEndpoint queryRebuild && !isAdmittedEndpoint request_data_rebuild && !isAdmittedEndpoint queryCheck && !isAdmittedEndpoint viewCheck &&
    !fitsAdmittedScope [⟨"query_rebuild", .workbench, ["query_rebuild"], none⟩] &&
    admitsConsolePane .sqlEditor && admitsConsolePane .diagnostics &&
    !admitsConsolePane .graphExplorer = true := by decide

example :
    let column := [("column", Value.integer 0)]
    let sort := Value.object (column ++ [("direction", .text "asc")])
    let filter := Value.object (column ++ [("operator", .text "contains"), ("value", .text "x")])
    let grid := ("grid", Value.object [("sort", .array [sort]), ("filters", .array [filter]), ("group_by", sort)])
    let page := endpointContract queryPage
    let fetch := endpointContract viewFetch
    [page, fetch].all (fun spec =>
      (witness 32 (inputShape spec.input)).any (fun args => match args with
        | .object fields => acceptsRequest spec (.object ((fields.filter (·.1 != "grid")) ++ [grid]))
        | _ => false) &&
      (witness 32 spec.output).any (fun body => match body with
        | .object fields => acceptsReply spec (.succeeded (.object
            ((fields.filter (·.1 != "groups")) ++
              [("groups", .array [.object [("value", .text "x"), ("count", .integer 1)]])])))
        | _ => false)) = true := by decide

example : components.all (fun caller =>
    build_model.callers.contains (.component caller) &&
      permitsComponentEdge caller .projectModel build_model.name) &&
    sectionBuilder .model .identity == none &&
    !(admittedEndpoints.any fun endpoint => endpoint.name == "compileModelAndTemplates") := by decide

example : [load_implementation, publish_as_is].all isAdmittedEndpoint &&
    [check_spec_bind, rename_component_directory, edit_spec_bind, reload_project_manifest,
     publish_project_manifest].all (fun endpoint => !isAdmittedEndpoint endpoint) &&
    !(stageOneDataCatalog.any fun object => object.qualifiedName == "iwe.bookmarks") = true := by decide

example :
    let scope : RuntimeScope := ⟨"project-a", "runtime-a", "instance-a"⟩
    let key : SectionKey := ⟨"AN-S-123", .formalClaim⟩
    let parsed : FormalSectionRow := ⟨⟨key, "hash", "2026-12-14"⟩, 1⟩
    (queue_formal_update { servingProject with foreground := none } scope .model key
      (some parsed) none []).isEmpty &&
    (queue_formal_update servingProject scope .model key (some parsed) (some parsed) []).isEmpty &&
    queue_formal_update servingProject scope .model key (some parsed) none [] ==
      [⟨"project-a", .model⟩] := by decide

example : servingProject.config.any (fun boot =>
    let connection : ConnectionBinding := ⟨"read-handle", boot.database, boot.scope.project,
      boot.scope.runtime, boot.scope.instanceId, .engineRuntime, .ro⟩
    let opened := { servingProject with
      stage := .databaseOpen
      databaseOpening := some ⟨boot.openingCall, connection⟩ }
    let receipt : ProjectSchemaCommit := ⟨boot.scope, boot.database, boot.dbInvocationId, "commit", stageOneStartupCatalog⟩
    (settleSchema opened receipt).any (·.stage == .schemaReady) &&
      (settleSchema opened { receipt with installed := stageOneStartupCatalog.drop 1 }).isNone &&
      (settleSchema opened { receipt with openingInvocationId := "other-open" }).isNone) := by decide

end Anechoic.Programmatic.Endpoint
