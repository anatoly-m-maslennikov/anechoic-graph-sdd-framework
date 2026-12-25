import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint

private def startingProject : RuntimeState :=
  { servingProject with foreground := none, foregroundPin := none }

private def ordinaryDispatch (state : RuntimeState) (access : PublicAccess) : Bool :=
  (selectTool state access (toolRegistry .mcp) .canonical modelRequest rebuildGrant).isSome

example :
    let staged := { servingProject with foreground := none }
    let started := servingProject.foreground.bind (commitForeground staged)
    started.any (fun state =>
      !state.archiveComplete && ordinaryDispatch state (publicAccess .mcp "invoke_tool")) &&
    !ordinaryDispatch staged (publicAccess .mcp "invoke_tool") := by decide

example :
    let caller := publicAccess .mcp "invoke_tool"
    let scope := caller.binding.scope
    [servingFixture { scope with project := "other-project" },
     servingFixture { scope with runtime := "other-runtime" },
     servingFixture { scope with instanceId := "other-instance" },
     { servingProject with stage := .terminated },
     { servingProject with foreground := servingProject.foreground.map fun receipt =>
        { receipt with scope := { receipt.scope with instanceId := "other-instance" } } }].all
      (fun state => !ordinaryDispatch state caller) = true := by decide

example : !ordinaryDispatch servingProject { publicAccess .mcp "invoke_tool" with instanceId := "stale" } &&
    (catalogFor (publicAccess .mcp "tool_catalog") (toolRegistry .mcp)).isSome := by decide

private def statusDispatch (state : RuntimeState) (access : PublicAccess) (name : String)
    (includeHealth : Bool) : Option SelectedTool :=
  let action := if name == "workbench_status" then .workbenchAction "console-project-a" "status" else .canonical
  let registry := { toolRegistry .iweConsole with tools := [⟨name, .workbench, [name], none⟩] }
  let request := { modelRequest with
    name := name
    arguments := .object [("include_health", .boolean includeHealth)] }
  let grant := { rebuildGrant with endpoint := name }
  selectTool state access registry action request grant

private def statusAccess (name : String) : PublicAccess :=
  publicAccess .iweConsole (if name == "workbench_status" then route_workbench.name else invoke_tool.name)

example : ["workbench_status", "iwe_console_status"].all (fun name =>
    let access := statusAccess name
    (statusDispatch startingProject access name true).isSome &&
    (statusDispatch startingProject access name false).isNone &&
    (statusDispatch startingProject { access with instanceId := "stale" } name true).isNone &&
    (statusDispatch { servingFixture { sharedProject.scope with instanceId := "stale" } with foreground := none }
      access name true).isNone &&
    (statusDispatch servingProject access name false).isSome) = true := by decide

example : [workbenchStatus "workbench_status" (some "status"), workbenchStatus "iwe_console_status" none].all
    (fun status => isWorkbenchStatus status && status.cases.all (·.effects.isEmpty)) = true := by decide

private def healthBody (mode state : String) : Value :=
  .object [("mode", .text mode), ("health", .object [("state", .text state)])]

private def liveHealthBody : Value :=
  .object [("mode", .text "live_index"), ("health", .object [("state", .text "ready")]),
    ("indexed_atom_count", .integer 20), ("archive_state", .text "pending"),
    ("ingestion_issue_count", .integer 0), ("ingestion_issues", .array [])]

private def statusReply (state : RuntimeState) (includeHealth : Bool) (payload : Value) : Bool :=
  let name := "workbench_status"
  (statusDispatch state (statusAccess name) name includeHealth).any fun selected =>
    (validateOwnerReplyEnvelope selected
      ⟨.workbench, name, modelRequest.exchangeId, sharedProject.receipt, .succeeded payload⟩).isSome

example : statusReply startingProject true (healthBody "startup_snapshot" "pending") &&
    !statusReply startingProject true (healthBody "startup_snapshot" "ready") &&
    !statusReply startingProject true liveHealthBody &&
    statusReply servingProject true liveHealthBody &&
    !statusReply servingProject true (.object [("mode", .text "live_index")]) &&
    !statusReply servingProject true (healthBody "startup_snapshot" "pending") &&
    statusReply servingProject false (.object [("mode", .text "live_index")]) = true := by decide

example : (selectTool servingProject (publicAccess .mcp "invoke_tool") (toolRegistry .mcp) .canonical
    { modelRequest with publicBaseUrl := some "https://other.test" } rebuildGrant).isNone := by decide
example : [invoke_tool, route_workbench, mcp_call_tool, submit_workspace_action].all
    (fun entry => acceptsReply entry (.partiallySucceeded (some (.object [
      ("result", .nullValue),
      ("project", .object [("prefix", .text "prj-a"), ("instance_id", .text "instance-a")])]))
      ⟨.sql, "refresh_failed", "Result refresh failed"⟩)) = true := by decide
example : consolePageBinding (.http "GET" "/anechoic/workbench/{project_name}") =
    consolePageBinding open_console.route := by decide

end Anechoic.Programmatic.Endpoint
