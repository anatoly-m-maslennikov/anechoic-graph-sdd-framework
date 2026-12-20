import project.anechoic_contract

namespace Anechoic.Programmatic.Endpoint

def adapterAction (provider : Component) (name : String) : Option Access :=
  match provider, name with
  | .dbAdapter, "open_read" | .dbAdapter, "read_sql" => some .dbRead
  | .dbAdapter, "open_write" | .dbAdapter, "write_sql" => some .dbWrite
  | .dbAdapter, "provision_database" => some .dbProvision
  | .fileAdapter, "open_file_read" | .fileAdapter, "read_file" => some .fileRead
  | .fileAdapter, "find_files" => some .fileFind
  | .fileAdapter, "open_file_write" | .fileAdapter, "apply_file_effects" => some .fileEdit
  | _, _ => none

def permitsComponentEdge (caller provider : Component) (name : String) : Bool :=
  if provider == .projectModel && name == "build_model" then true
  else if provider == .dbAdapter || provider == .fileAdapter then
    (adapterAction provider name).any (permitsCaller caller)
  else if caller == .mcp || caller == .iweConsole then
    publicToolProvider caller == some provider &&
      ["tool_catalog", "invoke_tool", "project_selection", "health", "route_workbench"].contains name
  else
    match provider with
    | .dbServer =>
      if name == "health" then caller == .engineRuntime
      else caller == .dbAdapter && ["create_database", "open_database", "execute_query"].contains name
    | .engineRuntime =>
      if name == "attach_shared_watcher" then
        [Component.anechoicLoader, .implementationLoader].contains caller
      else if name == "request_data_rebuild" then caller == .workbench
      else if name == "activate_formal_basis" then caller == .engineRuntime
      else if name == "admit_project" || name == "start_project" || name == "project_readiness" then
        caller == .apiBackend
      else ["dispatch_processor", "find_pending_formal_work", "reload_project_manifest"].contains name &&
        caller == .engineRuntime
    | .sourceLoaders => caller == .engineRuntime && ["start_loaders", "stop_loaders"].contains name
    | .anechoicLoader => name == "load_anechoic" && [Component.engineRuntime, .sourceLoaders].contains caller
    | .implementationLoader | .processors | .projectModel | .projectStructure
    | .architecture | .implementationAnalysis | .atomProjection =>
      caller == .engineRuntime
    | .componentLifecycle => name == "rename_component_directory" && caller == .engineRuntime
    | .atomLifecycle =>
      ["atom_lifecycle_create_update_atom", "atom_lifecycle_change_atom_status"].contains name &&
        (caller == .apiBackend || caller == .engineRuntime)
    | .specBindLifecycle => name == "edit_spec_bind" && (caller == .apiBackend || caller == .engineRuntime)
    | .workbench => caller == .apiBackend
    | .apiBackend => ["discover_tool_metadata", "health"].contains name && caller == .engineRuntime
    | .mcp => name == "health" && caller == .engineRuntime
    | _ => false

def permitsPrincipal (spec : Contract) (caller : Principal) : Bool :=
  match caller with
  | .component component => permitsComponentEdge component spec.owner spec.name
  | .operator =>
    match spec.owner with
    | .engineRuntime => ["admit_project", "start_project", "stop_project"].contains spec.name
    | .apiBackend => match spec.route with | .http .. => true | _ => false
    | .iweConsole => true
    | _ => false
  | .agent => (spec.owner == .mcp && spec.name != "health") ||
      (spec.owner == .apiBackend && ["tool_catalog", "invoke_tool"].contains spec.name)
  | .build => spec.owner == .apiBackend && spec.route == .build && spec.name == "export_openapi"

def dbSqlAdapter (spec : Contract) : Bool :=
  spec.owner == .dbAdapter && ["open_read", "open_write", "read_sql", "write_sql"].contains spec.name

def permitsProviderPrincipal (spec : Contract) (caller : Principal) : Bool :=
  if dbSqlAdapter spec then
    match caller with
    | .component _ => true
    | _ => false
  else permitsPrincipal spec caller

def validScope (scope : Scope) : Bool :=
  [scope.project, scope.runtime, scope.instanceId].all (fun part => !part.isEmpty)

def admits (spec : Contract) (grant : EndpointGrant) (observed : Scope)
    (caller : Principal) (provider : Component) (name : String) : Bool :=
  validScope observed && grant.scope == observed && grant.caller == caller && grant.provider == provider &&
  grant.endpoint == name && spec.callers.contains caller && permitsPrincipal spec caller &&
  spec.owner == provider && spec.name == name && permitsWork provider spec.work

def metadataOnly (spec : Contract) : Bool :=
  spec.cases.all fun branch => branch.effects.all (fun effect => effect == .metadata) &&
    !branch.faults.contains .unready

def permitsRoute (spec : Contract) : Bool :=
  match spec.route with
  | .http .. => spec.owner == .apiBackend || spec.owner == .iweConsole
  | .workbench .. => spec.owner == .workbench
  | .mcp .. => spec.owner == .mcp
  | .library => spec.owner == .dbAdapter || spec.owner == .fileAdapter
  | .build => spec.owner == .apiBackend
  | .internal => (spec.owner == .mcp && spec.name == "health") ||
      ![Component.mcp, .workbench, .dbAdapter, .fileAdapter].contains spec.owner

def directEffectsFit (spec : Contract) : Bool :=
  let admitted : List Effect := match spec.owner with
    | .atomLifecycle | .componentLifecycle | .specBindLifecycle | .fileAdapter => [.file]
    | .dbServer | .dbAdapter => [.database]
    | .anechoicLoader | .implementationLoader => [.staging, .diagnostics]
    | .engineRuntime => [.runtime, .projectBinding, .queue, .serving, .watcher]
    | .processors => [.database, .staging, .derived]
    | .projectModel =>
      if spec.name == "build_model" then [.derived, .appliedHash, .buildRecords] else [.derived, .appliedHash]
    | .projectStructure => [.derived, .appliedHash, .buildRecords]
    | .architecture => [.derived, .appliedHash, .buildRecords]
    | .implementationAnalysis => [.graph, .diagnostics]
    | .atomProjection => [.derived, .diagnostics]
    | .workbench => [.result, .savedSql, .workspace, .diagnostics]
    | .apiBackend => if spec.name == "export_openapi" then [.exportArtifact] else [.result, .metadata]
    | .mcp | .iweConsole => [.result, .metadata]
    | _ => []
  spec.cases.all (fun branch => branch.effects.all admitted.contains)

def validDelegation (spec : Contract) : Bool :=
  let metadataRoutes := ["discover_tool_metadata", "tool_catalog", "mcp_list_tools", "project_selection", "health"]
  permitsRoute spec && directEffectsFit spec && spec.callers.all (permitsProviderPrincipal spec) &&
    spec.callers.eraseDups.length == spec.callers.length &&
  (!metadataRoutes.contains spec.name || metadataOnly spec)

end Anechoic.Programmatic.Endpoint
