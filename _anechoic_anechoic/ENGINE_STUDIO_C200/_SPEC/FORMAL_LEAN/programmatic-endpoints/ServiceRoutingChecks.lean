import CatalogBindings

namespace Anechoic.Programmatic.Endpoint

def sharedProject : ProjectBinding := ⟨⟨"project-a", "runtime-a", "instance-a"⟩, "prj-a", "console-project-a", .shared "/a"⟩

def servingFixture (scope : Scope) : RuntimeState :=
  let runtimeScope : RuntimeScope := ⟨scope.project, scope.runtime, scope.instanceId⟩
  { stage := .anechoicRunning,
    config := some ⟨runtimeScope, "framework", "settings", "manifest", "bootstrap",
      ["atoms"], [], ⟨"database", "storage"⟩, "opening", .existing, []⟩,
    bootstrapManifest := some "manifest", foregroundPin := some "staging-2",
    anechoicPin := some "staging-2",
    foreground := some ⟨runtimeScope, .atomProjection, "framework", "bootstrap", "manifest",
      "staging-2", "publication"⟩ }

def servingProject : RuntimeState := servingFixture sharedProject.scope

def pinnedProject : ProjectBinding := { sharedProject with roots := .pinned "/mounted/a" "/host/a" }

example : [acceptsRoot sharedProject none, acceptsRoot sharedProject (some "/a")] =
    [false, true] := by decide
example : [none, some "/mounted/a", some "/host/a", some "/other"].map (acceptsRoot pinnedProject) =
    [true, true, true, false] := by decide

def publicAccess (caller : Component) (operation : String) : PublicAccess :=
  ⟨sharedProject, some "/a", "instance-a", .component caller,
    ⟨sharedProject.scope, .component caller, .apiBackend, operation⟩, "revision-1", some "https://browser.test"⟩

def toolRegistry (caller : Component) : ScopedToolRegistry :=
  ⟨sharedProject.scope, .component caller, "revision-1", [
    ⟨"query_rebuild", .workbench, ["query_rebuild"], none⟩]⟩

def modelRequest : RequestedTool :=
  ⟨"query_rebuild", "exchange-a", .object [("target", .text "Atoms")], some "session-a", some "https://browser.test"⟩

def rebuildGrant : EndpointGrant :=
  ⟨sharedProject.scope, .component .apiBackend, .workbench, "query_rebuild"⟩

def knownPartialRebuild : ReceivedOwnerReply :=
  ⟨.workbench, "query_rebuild", "exchange-a", sharedProject.receipt,
    .partiallySucceeded none ⟨.sql, "refresh_failed", "Result refresh failed"⟩⟩

def validatedOwnerReply (caller : Component) (response : ReceivedOwnerReply) : Option ReceivedOwnerReply :=
  (selectTool servingProject (publicAccess caller "invoke_tool") (toolRegistry caller) .canonical modelRequest rebuildGrant).bind
    (fun selected => validateOwnerReplyEnvelope selected response)

example : publicToolRoutes .mcp = publicToolRoutes .iweConsole ∧
    publicToolRoutes .workbench = none := by decide
example : [publicAccess .mcp "tool_catalog", { publicAccess .mcp "tool_catalog" with instanceId := "stale" }].map
    (fun access => (catalogFor access (toolRegistry .mcp)).isSome) = [true, false] := by decide
example : [(toolRegistry .iweConsole), { toolRegistry .mcp with revision := "old" }].all
    (fun registry => (catalogFor (publicAccess .mcp "tool_catalog") registry).isNone) = true := by decide
example :
    let registry := { toolRegistry .mcp with tools := [⟨"read_sql", .dbAdapter, ["read_sql"], none⟩] }
    let grant := ⟨sharedProject.scope, .component .apiBackend, .dbAdapter, "read_sql"⟩
    let arguments := (witness 32 (inputShape read_sql.input)).getD .nullValue
    admits read_sql grant sharedProject.scope (.component .apiBackend) .dbAdapter "read_sql" &&
      conforms 32 (inputShape read_sql.input) arguments &&
      (selectTool servingProject (publicAccess .mcp "invoke_tool") registry .canonical
        { modelRequest with name := "read_sql", arguments := arguments } grant).isNone = true := by decide
example : (selectTool servingProject (publicAccess .mcp "invoke_tool") (toolRegistry .mcp)
    .canonical { modelRequest with name := "dispatch_processor" } rebuildGrant).isNone := by decide
example : (selectTool servingProject (publicAccess .mcp "invoke_tool") (toolRegistry .mcp)
    .canonical modelRequest { rebuildGrant with endpoint := "query_run" }).isNone := by decide
example : (selectTool servingProject (publicAccess .iweConsole "route_workbench") (toolRegistry .iweConsole)
    (.workbenchAction "console-project-a" "rebuild") modelRequest rebuildGrant).isSome := by decide
example : [(.workbenchAction "console-project-a" "run"), (.workbenchInterface "other-project")].all
    (fun route => !(toolRegistry .iweConsole).tools.any (acceptsCompatibility route sharedProject)) =
    true := by decide
example : ([Component.mcp, .iweConsole].map fun caller =>
    (validatedOwnerReply caller knownPartialRebuild).map fun response => (response.project, replyKind response.reply)) =
    [some (sharedProject.receipt, .partiallySucceeded), some (sharedProject.receipt, .partiallySucceeded)] := by decide
example : [
    { knownPartialRebuild with project := ⟨"prj-a", "stale"⟩ },
    { knownPartialRebuild with endpoint := "query_run" },
    { knownPartialRebuild with exchangeId := "other-exchange" }].all
    (fun response => (validatedOwnerReply .mcp response).isNone) = true := by decide
example :
    let grant := (publicAccess .mcp "project_selection").ingressGrant
    [resolveProjectSelection sharedProject none (.component .mcp) grant,
     resolveProjectSelection sharedProject (some "/a") (.component .mcp) grant,
     resolveProjectSelection pinnedProject none (.component .mcp) grant].map Option.isSome =
      [false, true, true] := by decide
example : [discover_tool_metadata, tool_catalog, mcp_list_tools, project_selection].all metadataOnly &&
    export_openapi.route == .build && request_data_rebuild.callers == [.component .workbench] &&
    !permitsComponentEdge .mcp .engineRuntime "request_data_rebuild" &&
    !permitsComponentEdge .iweConsole .engineRuntime "request_data_rebuild" &&
    [.browserCodex, .embeddedMcpConsole, .consoleSnapshotCli, .projectReleaseCommands].all (fun surface => !admitsRetiredSurface surface) =
      true := by decide
theorem validatedReplyUnchanged (selected : SelectedTool) (response forwarded : ReceivedOwnerReply)
    (accepted : validateOwnerReplyEnvelope selected response = some forwarded) : forwarded = response := by
  unfold validateOwnerReplyEnvelope at accepted
  split at accepted
  · exact (Option.some.inj accepted).symm
  · contradiction

end Anechoic.Programmatic.Endpoint
