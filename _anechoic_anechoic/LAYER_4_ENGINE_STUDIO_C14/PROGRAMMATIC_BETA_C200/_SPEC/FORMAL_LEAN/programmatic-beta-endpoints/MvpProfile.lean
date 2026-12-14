import CompleteInventory
import CatalogBindings
import MvpDelivery

namespace Anechoic.Programmatic.Endpoint

/-- The full Draft remains available for later Beta slices. This list scopes MVP admission. -/
def deferredMvpEndpoints : List (Component × String) :=
  [(.implementationAnalysis, "check_spec_bind"), (.atomProjection, "publish_audit"),
   (.componentLifecycle, "rename_component_directory"), (.specBindLifecycle, "edit_spec_bind"),
   (.apiBackend, "discover_tool_metadata"), (.engineRuntime, "request_data_rebuild"),
   (.engineRuntime, "activate_formal_basis"), (.engineRuntime, "reload_project_manifest"),
   (.processors, "publish_project_manifest"), (.processors, "materialize_current_hashes"),
   (.workbench, "query_rebuild"), (.workbench, "query_check"), (.workbench, "view_check"),
   (.workbench, "query_run_saved"), (.workbench, "query_schema"), (.workbench, "workbench_status"),
   (.workbench, "iwe_console_atom_document"), (.workbench, "view_run_saved"),
   (.workbench, "workspace_list"), (.workbench, "view_create"), (.workbench, "view_duplicate"),
   (.workbench, "view_list"), (.workbench, "view_get"), (.workbench, "view_focus"),
   (.workbench, "view_rename"), (.workbench, "view_remove"), (.workbench, "view_save_sql"),
   (.workbench, "query_load"), (.workbench, "query_saved_list"), (.workbench, "view_save_existing"),
   (.workbench, "query_log_list"), (.workbench, "query_log_get")]

def inMvp (spec : Contract) : Bool := !deferredMvpEndpoints.contains (spec.owner, spec.name)

def mvpEndpoints : List Contract := (allEndpoints.filter inMvp).map mvpEndpointContract

def mvpEntry (entry : EndpointManifest) : EndpointManifest :=
  let spec := entry.declaration
  let solution :=
    if isMvpStorage spec then entry.solution.filter (· != .checkAdmittedGrant)
    else if spec.owner == .processors && spec.name == prepare_schema.name then [.loadTables, .settleSql]
    else if spec.owner == .engineRuntime && spec.name == dispatch_processor.name then [.manageQueue, .dispatchToOwner]
    else if spec.owner == .engineRuntime && spec.name == find_pending_formal_work.name then [.readDataSnapshot]
    else if [Component.projectModel, .projectStructure, .architecture].contains spec.owner then
      [.bindExactScope, .readDataSnapshot, .validateInputs, .buildOutput, .inspectOutput,
       .loadTables, .commitAppliedHashes, .recordBuildOutcome, .settleOwnerReply]
    else entry.solution
  let purpose :=
    if spec.owner == .engineRuntime && spec.name == dispatch_processor.name then
      "Dispatch one queued formal builder trigger."
    else entry.purpose
  { entry with declaration := mvpEndpointContract spec, purpose, solution }

def mvpComponentInventory (component : Component) : SpecInventory :=
  let all := componentInventory component
  { all with
    component := { all.component with direct := (all.component.direct.filter inMvp).map mvpEndpointContract }
    direct := (all.direct.filter (inMvp ∘ EndpointManifest.declaration)).map mvpEntry
    groups := all.groups.filterMap fun group =>
      let members := (group.members.filter inMvp).map mvpEndpointContract
      if members.isEmpty then none else some { group with members := members } }

def mvpDirectPaths : List (String × String) :=
  ("status", "iwe_console_status") ::
    mvpEndpoints.filterMap (fun spec => match spec.route with
      | .workbench operation (some path) => some (path, operation)
      | _ => none)

def mvpPublicTool (spec : Contract) : Option RegistryTool :=
  match spec.owner, spec.route with
  | .workbench, .workbench operation _ => some ⟨operation, spec.owner, [spec.name], none⟩
  | .atomLifecycle, .internal => some ⟨spec.name, spec.owner, [spec.name], none⟩
  | _, _ => none

def mvpPublicTools : List RegistryTool := mvpEndpoints.filterMap mvpPublicTool

private def registryKey (tool : RegistryTool) : String × Component × List String :=
  (tool.publicName, tool.provider, tool.endpoints)

/-- Scope and caller admission derive a subset of the packaged registry. -/
def fitsMvpScope (tools : List RegistryTool) : Bool :=
  let expected := mvpPublicTools.map registryKey
  uniqueNames (tools.map (·.publicName)) && tools.all (fun tool => expected.contains (registryKey tool))

/-- Intersect prior Project and caller admission with the MVP MCP exposure. -/
def mvpCallerRegistry (caller : Principal) (registry : ScopedToolRegistry) : ScopedToolRegistry :=
  if caller == .component .mcp then
    { registry with tools := registry.tools.filter fun tool =>
        [atom_lifecycle_create_update_atom.name, atom_lifecycle_change_atom_status.name,
          queryRun.name, queryPage.name].contains tool.publicName }
  else registry

def fitsMvpRegistry (tools : List RegistryTool) : Bool :=
  fitsMvpScope tools && tools.length == mvpPublicTools.length

private def mvpToolDescriptor (tool : FormalToolDescriptor) : FormalToolDescriptor :=
  { tool with
    variants := tool.variants.map fun variant =>
      match mvpEndpoints.find? (fun spec => spec.owner == variant.provider && spec.name == variant.endpoint) with
      | some spec => { variant with input := spec.input, output := spec.output }
      | none => variant }

def mvpCatalogFor (access : PublicAccess) (registry : ScopedToolRegistry) :
    Option (ProjectReceipt × List FormalToolDescriptor) :=
  if fitsMvpScope registry.tools then
    (catalogFor access (mvpCallerRegistry access.caller registry)).map fun (project, tools) => (project, tools.map mvpToolDescriptor)
  else none

def mvpOpenApi (version : String) (registry : PackagedToolRegistry) : Option OpenApiBuildBasis :=
  if fitsMvpRegistry registry.tools then
    (openApiBuildBasis version registry).map fun basis => { basis with tools := basis.tools.map mvpToolDescriptor }
  else none

def selectMvpTool (runtime : RuntimeState) (access : PublicAccess) (registry : ScopedToolRegistry)
    (route : InvocationRoute) (request : RequestedTool) (delegation : EndpointGrant) :
    Option SelectedTool := do
  if !fitsMvpScope registry.tools then none else
    let selected ← selectToolWithPaths mvpDirectPaths runtime access
      (mvpCallerRegistry access.caller registry) route request delegation
    let contract := mvpEndpointContract selected.owner
    let args := match request.arguments with | .nullValue => .object [] | args => args
    if acceptsRequest contract args then
      some { selected with
        owner := contract
        request := if mvpResultReader contract then
          { selected.request with arguments := mvpDeliveryArguments contract args }
        else selected.request }
    else none

/-- Apply this to Workspace Open/Get before the MVP Console uses a fresh Beta Workspace. -/
def admitsMvpWorkspace (body : Value) : Bool :=
  coherentWorkspaceReply body && (workbenchField body "views").any fun views =>
    match views with | .array [_] => true | _ => false

def validateMvpOwnerReply (selected : SelectedTool) (reply : ReceivedOwnerReply) :
    Option ReceivedOwnerReply := do
  if !inMvp selected.owner then none else
    let checked ← validateOwnerReplyEnvelope { selected with owner := mvpEndpointContract selected.owner } reply
    if [workspaceOpen.name, workspaceGet.name].contains selected.owner.name then
      match checked.reply with
      | .succeeded body => if admitsMvpWorkspace body then some checked else none
      | _ => some checked
    else some checked

example : mvpEndpoints.length = 53 ∧ deferredMvpEndpoints.length = 32 ∧
    (components.flatMap (fun c => (mvpComponentInventory c).seeds)).length = 1 := by decide
example : (mvpComponentInventory .workbench).groups.map (·.identity.name) =
    ["queries", "workspaces"] := by decide
example : mvpDirectPaths.eraseDups.length = mvpDirectPaths.length ∧
    mvpDirectPaths.contains ("status", "iwe_console_status") ∧
    !mvpDirectPaths.contains ("status", "workbench_status") ∧
    !mvpDirectPaths.contains ("rebuild", "query_rebuild") ∧
    !mvpDirectPaths.contains ("check", "query_check") := by decide

end Anechoic.Programmatic.Endpoint
