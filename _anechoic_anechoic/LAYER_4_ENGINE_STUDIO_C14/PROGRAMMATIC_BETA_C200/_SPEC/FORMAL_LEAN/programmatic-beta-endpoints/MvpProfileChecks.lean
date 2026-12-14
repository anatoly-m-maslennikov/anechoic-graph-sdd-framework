import MvpProfile
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint

private def statusRequest : RequestedTool :=
  { modelRequest with name := "iwe_console_status", arguments := .object [] }

private def statusRegistry : ScopedToolRegistry :=
  { toolRegistry .iweConsole with tools := mvpPublicTools.filter (·.publicName == statusRequest.name) }

private def statusGrant : EndpointGrant := { rebuildGrant with endpoint := statusRequest.name }

example : (selectMvpTool servingProject (publicAccess .iweConsole "route_workbench") statusRegistry
    (.workbenchAction "console-project-a" "status") statusRequest statusGrant).isSome := by decide

example :
    let access := publicAccess .mcp "invoke_tool"
    let registry := { toolRegistry .mcp with tools := mvpPublicTools }
    let run := { modelRequest with name := "query_run", arguments := .object [("sql", .text "SELECT 1")] }
    let allowed := { rebuildGrant with endpoint := "query_run" }
    (selectMvpTool servingProject access registry .canonical run allowed).any (fun selected =>
      workbenchText selected.request.arguments "result_delivery" == some "inline" &&
      workbenchText selected.request.arguments "result_format" == some "json_matrix") ∧
    (selectMvpTool servingProject access registry .canonical
      { run with arguments := .object [("sql", .text "SELECT 1"), ("result_delivery", .text "file")] } allowed).isNone ∧
    (selectMvpTool servingProject access registry .canonical
      { run with arguments := .object [("sql", .text "SELECT 1"), ("save", .boolean true)] } allowed).isNone ∧
    (selectMvpTool servingProject access
      { registry with tools := [⟨"query_run", .workbench, ["query_run_saved"], none⟩] } .canonical
      run { allowed with endpoint := "query_run_saved" }).isNone := by decide

example :
    let prepared : PackagedToolRegistry := ⟨"mvp", mvpPublicTools⟩
    let scopedInput := { toolRegistry .mcp with tools := mvpPublicTools }
    let mcpNames := [queryRun.name, queryPage.name, atom_lifecycle_create_update_atom.name,
      atom_lifecycle_change_atom_status.name]
    let httpNames := (mvpOpenApi "framework" prepared).map (fun api => api.tools.map (·.name))
    let advertised := (mvpCatalogFor (publicAccess .mcp "tool_catalog") scopedInput).map
      (fun data => data.2.map (·.name))
    httpNames.any (fun names => names.contains workspaceOpen.name && names.contains viewRun.name) ∧
    advertised = httpNames.map (List.filter mcpNames.contains) ∧
    advertised.any (fun names => names.length == 4 && mcpNames.all names.contains) := by decide

example :
    let call := fun (caller : Component) (operation : String) (route : InvocationRoute) (target : Contract) =>
      let registry := { toolRegistry caller with tools := mvpPublicTools }
      let args := (witness 32 (inputShape target.input)).getD .nullValue
      selectMvpTool servingProject (publicAccess caller operation) registry route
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
    admitsMvpWorkspace (workspace [first]) = true ∧
    admitsMvpWorkspace (workspace []) = false ∧
    admitsMvpWorkspace (workspace [first, .object [("id", .text "second")]]) = false := by decide

example :
    let args := [("sql", Value.text "SELECT 1")]
    let run := mvpEndpointContract queryRun
    acceptsRequest run (.object args) ∧
    acceptsRequest run (.object (args ++ [("result_delivery", .text "inline"), ("result_format", .text "json_matrix")])) ∧
    !acceptsRequest run (.object (args ++ [("result_delivery", .text "file")])) ∧
    !acceptsRequest run (.object (args ++ [("result_delivery", .text "auto")])) ∧
    !acceptsRequest run (.object (args ++ [("result_format", .text "csv")])) ∧
    !acceptsRequest run (.object (args ++ [("result_format", .text "toon")])) := by decide

example :
    let page := mvpEndpointContract queryPage
    let run := mvpEndpointContract queryRun
    let view := mvpEndpointContract viewFetch
    [page, run, view].all (fun spec =>
      validContract spec && schemaWitnesses spec && coveredShapeCases spec &&
        !spec.cases.any (·.kind == .partiallySucceeded)) = true := by decide

example :
    let spec := mvpEndpointContract queryPage
    (witness 32 spec.output).any (fun reply =>
      match reply with
      | .object fields =>
        acceptsReply spec (.succeeded reply) &&
          !acceptsReply spec (.succeeded (.object ((fields.filter (·.1 != "rows")) ++ [("csv", .text "cells")])))
      | _ => false) = true := by decide

example :
    let tools := mvpPublicTools
    let source : PackagedToolRegistry := ⟨"mvp", tools⟩
    let scopedInput := { toolRegistry .mcp with tools := tools }
    let findInput := fun (catalog : List FormalToolDescriptor) =>
      (catalog.find? (·.name == queryRun.name)).bind (fun tool => tool.variants.head?.map (·.input))
    let parameters := [("sql", Value.text "SELECT 1")]
    let inlineOnly := fun input =>
      conforms 32 (inputShape input) (.object (parameters ++ [("result_delivery", .text "inline")])) &&
      !conforms 32 (inputShape input) (.object (parameters ++ [("result_delivery", .text "file")])) &&
      !conforms 32 (inputShape input) (.object (parameters ++ [("result_format", .text "csv")]))
    ((mvpOpenApi "framework" source).bind (findInput ∘ OpenApiBuildBasis.tools)).any inlineOnly ∧
    ((mvpCatalogFor (publicAccess .mcp "tool_catalog") scopedInput).bind (findInput ∘ Prod.snd)).any inlineOnly :=
      by decide

example :
    !inMvp queryRebuild && !inMvp request_data_rebuild && !inMvp queryCheck && !inMvp viewCheck &&
    !fitsMvpScope [⟨"query_rebuild", .workbench, ["query_rebuild"], none⟩] &&
    admitsMvpConsolePane .sqlEditor && admitsMvpConsolePane .diagnostics &&
    !admitsMvpConsolePane .graphExplorer = true := by decide

example :
    let column := [("column", Value.integer 0)]
    let sort := Value.object (column ++ [("direction", .text "asc")])
    let filter := Value.object (column ++ [("operator", .text "contains"), ("value", .text "x")])
    let grid := ("grid", Value.object [("sort", .array [sort]), ("filters", .array [filter]), ("group_by", sort)])
    let page := mvpEndpointContract queryPage
    let fetch := mvpEndpointContract viewFetch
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
    rebuild_model.callers.contains (.component caller) &&
      permitsComponentEdge caller .projectModel rebuild_model.name) &&
    !(mvpEndpoints.any fun endpoint => endpoint.name == "compileModelAndTemplates") &&
    !inMvp check_spec_bind := by decide

example :
    let scope : RuntimeScope := ⟨"project-a", "runtime-a", "instance-a"⟩
    let key : SectionKey := ⟨"AN-S-123", .identity⟩
    let parsed : MvpFormalSectionRow := ⟨⟨key, "hash", "2026-12-14"⟩, 1⟩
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
    let receipt : MvpSchemaCommit := ⟨boot.scope, boot.database, boot.dbInvocationId, "commit", mvpDataCatalog⟩
    (settleMvpSchema opened receipt).any (·.stage == .schemaReady) &&
      (settleMvpSchema opened { receipt with installed := mvpDataCatalog.drop 1 }).isNone &&
      (settleMvpSchema opened { receipt with openingInvocationId := "other-open" }).isNone) := by decide

end Anechoic.Programmatic.Endpoint
