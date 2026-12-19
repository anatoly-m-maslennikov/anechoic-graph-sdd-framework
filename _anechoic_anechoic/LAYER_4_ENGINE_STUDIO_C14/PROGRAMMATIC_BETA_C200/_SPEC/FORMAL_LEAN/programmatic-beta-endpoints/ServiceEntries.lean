import EntryManifest

namespace Anechoic.Programmatic.Endpoint

def toolSteps : List Step :=
  [.bindExactScope, .checkAdmittedGrant, .lookUpFiles, .planFileEffects,
    .verifyPreconditions, .applyFileEffects, .confirmReadBack]

def toolEntries : List EndpointDeclaration := [
  ⟨atom_lifecycle_create_update_atom, "Create or edit the requested Atom revision.",
    .bindExactScope :: .checkAdmittedGrant :: .readLifecycleBasis :: toolSteps.drop 2⟩,
  ⟨atom_lifecycle_change_atom_status, "Apply the admitted Atom status transition.",
    .bindExactScope :: .checkAdmittedGrant :: .readLifecycleBasis :: toolSteps.drop 2⟩,
  ⟨rename_component_directory, "Rename the admitted Component directory and its required references.", toolSteps⟩,
  ⟨edit_spec_bind, "Edit the Spec Bind at the requested carrier.", toolSteps⟩]

def backendEntries : List EndpointDeclaration := [
  ⟨tool_catalog, "Describe the tools exposed for the admitted Project.",
    [.bindProject, .useToolRegistry, .readMetadata]⟩,
  ⟨invoke_tool, "Dispatch a registered Tool and return the owner's outcome.",
    [.bindProject, .useToolRegistry, .dispatchToOwner, .settleOwnerReply]⟩,
  ⟨project_selection, "Resolve the caller's Project binding.", [.bindProject, .readMetadata]⟩,
  ⟨health, "Report Backend transport readiness.", [.readMetadata]⟩,
  ⟨discover_tool_metadata, "Read Tool descriptors for discovery.", [.bindProject, .useToolRegistry, .readMetadata]⟩,
  ⟨export_openapi, "Export the admitted Backend API description.", [.useToolRegistry, .exportOpenApi]⟩,
  ⟨route_workbench, "Forward an IWE Console Services request to its owner.",
    [.bindProject, .dispatchToOwner, .settleOwnerReply]⟩]

def clientEntries : List EndpointDeclaration := [
  ⟨mcp_list_tools, "Present the Backend tools that MCP can expose.",
    [.bindProject, .forwardHttp, .readMetadata]⟩,
  ⟨mcp_call_tool, "Forward one admitted client Tool invocation.",
    [.bindProject, .forwardHttp, .settleOwnerReply]⟩,
  ⟨open_console, "Open the browser Console for the selected Project.", [.bindProject, .renderConsole]⟩,
  ⟨select_workspace, "Select a Workspace in the current Project.",
    [.bindProject, .forwardHttp, .readWorkspace]⟩,
  ⟨submit_workspace_action, "Submit a Workspace action to the Backend.",
    [.bindProject, .forwardHttp, .settleOwnerReply]⟩,
  ⟨mcp_health, "Report MCP transport readiness to Engine Runtime.", [.readMetadata]⟩]

end Anechoic.Programmatic.Endpoint
