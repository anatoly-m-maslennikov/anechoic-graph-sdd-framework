open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

private def test_context : McpContext := ⟨"/project", "agent-session"⟩
private def test_target : McpBackendTarget :=
  ⟨⟨some "/project", "runtime-instance"⟩, none⟩
private def test_request : McpRequest :=
  ⟨test_context, atom_lifecycle_create_update_atom.name, .object []⟩

#guard match _root_.mcp_call_tool test_target test_request "exchange" "trace" (fun input =>
    if input.target.instance_id == "runtime-instance" && input.target.project_root == some "/project" &&
      input.request.exchangeId == "exchange" && input.request.sessionId == some "agent-session" &&
      input.request.name == test_request.name then
      .received ⟨test_context, "exchange", .failed (.invalid_input "owner refused")⟩
    else .not_dispatched) with
  | .failed (.invalid_input "owner refused") => true
  | _ => false

#guard match _root_.mcp_call_tool test_target test_request "exchange" "trace"
    (fun _ => .received ⟨{ test_context with session_id := "foreign" }, "exchange",
      .failed (.invalid_input "owner refused")⟩) with
  | .failed (.internal_error (.outcome_unknown "exchange") "trace") => true
  | _ => false

#guard match _root_.mcp_call_tool test_target { test_request with name := queryRun.name } "exchange" "trace"
    (fun _ => .terminal_unavailable) with
  | .failed (.invalid_input "Invalid MCP lifecycle invocation") => true
  | _ => false

#guard match _root_.mcp_list_tools test_target test_context "exchange" "trace"
    (fun input =>
      if input.instance_id == "runtime-instance" && input.project_root == some "/project" then
        .received ⟨test_context, "exchange", .ok (⟨"PROJECT", "runtime-instance"⟩, [])⟩
      else .not_dispatched) with
  | .error (.internal_error .catalog_unavailable "trace") => true
  | _ => false

#guard
  let tools : List FormalToolDescriptor := publicTools.filter admits_tool |>.filterMap fun tool =>
    admittedEndpoints.find? (fun endpoint => endpoint.owner == tool.provider && endpoint.name == tool.publicName)
    |>.map fun endpoint => ⟨tool.publicName, none, [⟨endpoint.owner, endpoint.name, endpoint.input, endpoint.output⟩]⟩
  match _root_.mcp_list_tools test_target test_context "exchange" "trace" (fun _ =>
      .received ⟨test_context, "exchange", .ok (⟨"PROJECT", "runtime-instance"⟩, tools)⟩) with
  | .ok observed => complete_lifecycle_catalog observed
  | _ => false

#guard match _root_.mcp_list_tools test_target { test_context with project_folder := "/foreign" } "exchange" "trace"
    (fun _ => .terminal_unavailable) with
  | .error (.invalid_input "Invalid Project target") => true
  | _ => false

#guard
  [none, some "/foreign"].all fun root =>
    let target := { test_target with catalog_request := { test_target.catalog_request with project_root := root } }
    match _root_.mcp_call_tool target test_request "exchange" "trace" (fun _ => .terminal_unavailable) with
    | .failed (.invalid_input "Invalid Project target") => true
    | _ => false

#guard
  let name := atom_lifecycle_change_atom_status.name
  let requested := { test_request with name := name }
  let public_result := statusChangeReference ⟨"AN-S-456", 3⟩
  match _root_.mcp_call_tool test_target requested "exchange" "trace" (fun input =>
      .received ⟨test_context, input.request.exchangeId,
        .terminal ⟨.atomLifecycle, input.request.name, input.request.exchangeId,
          ⟨"AN", "runtime-instance"⟩, .succeeded public_result⟩⟩) with
  | .terminal response => (response.reply.payload.bind (fun payload => workbenchText payload "ref_id")) == some "AN-S-456@3"
  | _ => false
