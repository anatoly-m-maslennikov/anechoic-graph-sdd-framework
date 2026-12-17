open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

private def backend_fixture (endpoint : String) : BackendContext :=
  ⟨servingProject, publicAccess .mcp endpoint, { toolRegistry .mcp with tools := publicTools }⟩

#guard !backend_tool_callers.permits (backend_principal (.component .iweConsole))

private def target_fixture : CatalogRequest := ⟨some "/a", "instance-a"⟩

private def request_fixture : InvokeRequest :=
  let request := { modelRequest with
    name := atom_lifecycle_change_atom_status.name
    arguments := .object [("atom_id", .text "AN-S-123"), ("target_status", .text "ready")] }
  ⟨target_fixture, request⟩

private def grant_fixture : EndpointGrant :=
  ⟨sharedProject.scope, .component .apiBackend, .atomLifecycle, request_fixture.request.name⟩

#guard match _root_.tool_catalog (backend_fixture "tool_catalog") target_fixture "trace" with
  | .ok (project, catalog) =>
    let names := catalog.map (·.name)
    project == sharedProject.receipt && names.length == 2 && lifecycle_tool_names.all names.contains
  | _ => false

#guard match _root_.invoke_tool (backend_fixture "invoke_tool") request_fixture grant_fixture
    (fun _ => .terminal_unavailable) "trace" with
  | .failed (.internal_error (.outcome_unknown "exchange-a") "trace") => true
  | _ => false

#guard
  let fixture := backend_fixture "invoke_tool"
  let starting := { fixture with runtime := { fixture.runtime with foreground := none } }
  match _root_.invoke_tool starting request_fixture grant_fixture (fun _ => .terminal_unavailable) "trace" with
  | .failed (.internal_error .route_unavailable "trace") => true
  | _ => false

#guard
  let foreign := { request_fixture with target := { target_fixture with instance_id := "other" } }
  match _root_.invoke_tool (backend_fixture "invoke_tool") foreign grant_fixture (fun _ => .terminal_unavailable) "trace" with
  | .failed (.invalid_input _) => true
  | _ => false
