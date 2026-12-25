import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint

private def catalogProject : ProjectBinding :=
  ⟨⟨"project-a", "runtime-a", "instance-a"⟩, "prefix-a", "project-name-a", .shared "/project-a"⟩

private def catalogAccess (caller : Component) : PublicAccess :=
  ⟨catalogProject, some "/project-a", "instance-a", .component caller,
    ⟨catalogProject.scope, .component caller, .apiBackend, tool_catalog.name⟩, "revision-a", none⟩

private def queryRunEntry : RegistryTool :=
  ⟨"query_run", .workbench, ["query_run", "query_run_saved"], some "Run a query"⟩

private def catalogRegistry (caller : Component) : ScopedToolRegistry :=
  ⟨catalogProject.scope, .component caller, "revision-a", [queryRunEntry]⟩

example :
    let expected : FormalToolDescriptor := ⟨"query_run", some "Run a query",
      [⟨.workbench, "query_run", queryRun.input, queryRun.output⟩,
       ⟨.workbench, "query_run_saved", queryRunSaved.input, queryRunSaved.output⟩]⟩
    (catalogFor (catalogAccess .mcp) (catalogRegistry .mcp)).map Prod.snd = some [expected] ∧
      (catalogFor (catalogAccess .iweConsole) (catalogRegistry .iweConsole)).map Prod.snd =
        some [expected] ∧
      (openApiBuildBasis "1.2.3" ⟨"digest-a", [queryRunEntry]⟩).map (·.tools) =
        some [expected] := by exact ⟨rfl, rfl, rfl⟩

example : (openApiBuildBasis "1.2.3" ⟨"digest-a", [
    { queryRunEntry with endpoints := ["query_page"] }]⟩).isNone ∧
    (openApiBuildBasis "" ⟨"digest-a", [queryRunEntry]⟩).isNone := by decide

example :
    let access := { catalogAccess .mcp with
      ingressGrant := ⟨catalogProject.scope, .component .mcp, .apiBackend, invoke_tool.name⟩ }
    let grant := ⟨catalogProject.scope, .component .apiBackend, .workbench, queryRunSaved.name⟩
    let request := ⟨"query_run", "exchange-saved", .object [("sql", .text "SELECT 1"),
      ("save", .boolean true)], some "session-a", none⟩
    (selectTool (servingFixture catalogProject.scope) access (catalogRegistry .mcp) .canonical request grant).map (·.owner.name) =
      some queryRunSaved.name := by decide

private def openWorkspaceRequest : RequestedTool :=
  ⟨"workspace_open", "exchange-workspace", .object [("session_id", .text "session-a")],
    some "session-a", some "https://console.test"⟩

private def workspaceResult (root id : String) : Value :=
  .object [("project_root", .text root), ("workspace_id", .text id), ("active_view_id", .text "active"),
    ("views", .array [.object [("id", .text "active"), ("cursor_position", .integer 0),
      ("revision", .integer 0), ("sql", .text "SELECT 1")]])]

example :
    let selected : SelectedTool := ⟨catalogProject, workspaceOpen, .component .iweConsole, openWorkspaceRequest, true⟩
    let reply : ReceivedOwnerReply :=
      ⟨.workbench, workspaceOpen.name, openWorkspaceRequest.exchangeId, catalogProject.receipt,
        .succeeded (workspaceResult "/project-a" "one")⟩
    let url := "https://console.test/anechoic/iwe-console/project-name-a?workspace=one"
    let requestUrl := fun id => if id == "one" then some url else none
    let metadata : WorkspaceReplyBinding := ⟨"project-name-a", url⟩
    validatesWorkspaceBinding selected reply requestUrl metadata &&
      !validatesWorkspaceBinding selected reply requestUrl { metadata with projectName := "project-a" } &&
      !validatesWorkspaceBinding selected reply requestUrl { metadata with workspaceUrl := url ++ "wrong" } &&
      !validatesWorkspaceBinding selected
        { reply with reply := .succeeded (workspaceResult "/other-project" "one") } requestUrl metadata &&
      !validatesWorkspaceBinding selected
        { reply with reply := .succeeded (workspaceResult "/project-a" "other-workspace") } requestUrl metadata := by decide

example :
    let body := (witness 32 queryPage.output).getD .nullValue
    let request : RequestedTool :=
      ⟨"query_page", "exchange-page", .object [("query_id", .text "value")], some "session-a", none⟩
    let selected : SelectedTool := ⟨catalogProject, queryPage, .component .iweConsole, request, true⟩
    let other := { selected with request := { request with
      arguments := .object [("query_id", .text "other-result")] } }
    let received : ReceivedOwnerReply :=
      ⟨.workbench, "query_page", request.exchangeId, catalogProject.receipt, .succeeded body⟩
    (validateOwnerReplyEnvelope selected received).isSome ∧
      (validateOwnerReplyEnvelope other received).isNone := by decide

example :
    let wrapped := Reply.failedWithValue (.object [
      ("result", .object [("status", .text "failed")]),
      ("project", .object [("prefix", .text "prefix-a"), ("instance_id", .text "instance-a")])])
      ⟨.sql, "run_failed", "SQL failed"⟩
    [invoke_tool, route_workbench, mcp_call_tool, submit_workspace_action].all
      (fun endpoint => acceptsReply endpoint wrapped) = true ∧
      acceptsReply select_workspace wrapped = false := by decide

example : metadataOnly health && health.route == .http "GET" "/health" &&
    health.owner == .apiBackend && project_readiness.owner == .engineRuntime &&
    project_readiness.route == .internal &&
    !permitsPrincipal export_openapi (.component .mcp) = true := by decide

example :
    let retired := { queryRunEntry with publicName := "query_template", endpoints := ["query_template"] }
    let registry := { catalogRegistry .mcp with tools := [queryRunEntry, retired] }
    let access := { catalogAccess .mcp with
      ingressGrant := ⟨catalogProject.scope, .component .mcp, .apiBackend, invoke_tool.name⟩ }
    let grant := ⟨catalogProject.scope, .component .apiBackend, .workbench, "query_template"⟩
    let request : RequestedTool := ⟨"query_template", "exchange-template", .object [], none, none⟩
    (catalogFor (catalogAccess .mcp) registry).isNone ∧
      (openApiBuildBasis "1.2.3" ⟨"digest-a", registry.tools⟩).isNone ∧
      (selectTool (servingFixture catalogProject.scope) access registry .canonical request grant).isNone := by decide

example :
    let retiredEntry := { queryRunEntry with publicName := "query_template" }
    let retiredRoute := { queryRun with route := .workbench "query_template" none }
    let retiredTarget := { queryRun with name := "query_template" }
    matchesPublicTarget retiredEntry retiredRoute = false ∧
      matchesPublicTarget queryRunEntry retiredTarget = false := by decide

example : ["local_release_command", "public_release_command"].all (fun name =>
    let retired := { queryRunEntry with publicName := name, endpoints := [name] }
    let registry := { catalogRegistry .mcp with tools := [queryRunEntry, retired] }
    let access := { catalogAccess .mcp with
      ingressGrant := ⟨catalogProject.scope, .component .mcp, .apiBackend, invoke_tool.name⟩ }
    let grant := ⟨catalogProject.scope, .component .apiBackend, .workbench, name⟩
    let request : RequestedTool := ⟨name, "exchange-release", .object [], none, none⟩
    let backendAccess := { access with
      caller := .operator
      ingressGrant := ⟨catalogProject.scope, .operator, .apiBackend, invoke_tool.name⟩ }
    (catalogFor (catalogAccess .mcp) registry).isNone &&
      (openApiBuildBasis "1.2.3" ⟨"digest-a", registry.tools⟩).isNone &&
      (selectTool (servingFixture catalogProject.scope) access registry .canonical request grant).isNone &&
      (selectTool (servingFixture catalogProject.scope) backendAccess { registry with caller := .operator } .canonical request grant).isNone) =
    true := by decide

example : ["local_release_command", "public_release_command"].all (fun name =>
    let retiredEntry := { queryRunEntry with publicName := name }
    let retiredRoute := { queryRun with route := .workbench name none }
    let retiredTarget := { queryRun with name := name }
    !matchesPublicTarget retiredEntry retiredRoute &&
      !matchesPublicTarget queryRunEntry retiredTarget &&
      (components.all (fun owner => (findEndpoint owner name).isNone))) = true := by decide

end Anechoic.Programmatic.Endpoint
