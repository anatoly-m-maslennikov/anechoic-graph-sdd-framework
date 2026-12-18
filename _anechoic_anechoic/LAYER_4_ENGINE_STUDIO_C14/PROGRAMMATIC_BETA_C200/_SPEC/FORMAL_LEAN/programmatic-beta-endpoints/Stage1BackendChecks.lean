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

private def returns_lifecycle_result (name : String) (arguments payload : Value) : Bool :=
  let request := { request_fixture with request := { request_fixture.request with name := name, arguments := arguments } }
  let grant := { grant_fixture with endpoint := name }
  match _root_.invoke_tool (backend_fixture "invoke_tool") request grant
      (fun selected => .received ⟨.atomLifecycle, name, selected.request.exchangeId,
        selected.binding.receipt, .succeeded payload⟩) "trace" with
  | .terminal response => response.reply.payload.any (fun returned => lifecycleArguments returned == lifecycleArguments payload)
  | _ => false

#guard
  let status_result := statusChangeReference ⟨"AN-S-456", 3⟩
  returns_lifecycle_result atom_lifecycle_change_atom_status.name request_fixture.request.arguments status_result &&
  workbenchText status_result "ref_id" == some "AN-S-456@3"

#guard (witness 32 authoredAtomResult).any fun result =>
  let edit : Value := .object [("atom_id", Value.text "AN-S-123@3-draft"), ("edit", .boolean true)]
  returns_lifecycle_result atom_lifecycle_create_update_atom.name (.object []) result &&
    returns_lifecycle_result atom_lifecycle_create_update_atom.name edit result
