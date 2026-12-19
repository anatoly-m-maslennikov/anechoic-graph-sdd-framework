import CompleteInventory
import CatalogBindings
import ResultDelivery

namespace Anechoic.Programmatic.Endpoint

/-- The full Draft remains available for later Beta slices. This list identifies deferred Endpoints. -/
def deferredEndpoints : List (Component × String) :=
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

def isAdmittedEndpoint (spec : Contract) : Bool := !deferredEndpoints.contains (spec.owner, spec.name)

def admittedEndpoints : List Contract := (allEndpoints.filter isAdmittedEndpoint).map endpointContract

def admittedEntry (entry : EndpointDeclaration) : EndpointDeclaration :=
  let spec := entry.declaration
  let solution :=
    if isStorage spec then entry.solution.filter (· != .checkAdmittedGrant)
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
  { entry with declaration := endpointContract spec, purpose, solution }

def admittedComponentInventory (component : Component) : SpecInventory :=
  let all := componentInventory component
  { all with
    component := { all.component with direct := (all.component.direct.filter isAdmittedEndpoint).map endpointContract }
    direct := (all.direct.filter (isAdmittedEndpoint ∘ EndpointDeclaration.declaration)).map admittedEntry
    groups := all.groups.filterMap fun group =>
      let members := (group.members.filter isAdmittedEndpoint).map endpointContract
      if members.isEmpty then none else some { group with members := members } }

def selectedEndpoints (selected : List EntryIdentity) : List Contract :=
  (endpointDeclarations.filter (fun entry => selected.contains entry.identity)).map
    (fun entry => (admittedEntry entry).declaration)

def selectedComponentInventory (selected : List EntryIdentity) (component : Component) : SpecInventory :=
  let all := componentInventory component
  let includes := fun (spec : Contract) => selected.contains ⟨spec.owner, spec.name, .endpoint⟩
  { all with
    component := { all.component with direct := (all.component.direct.filter includes).map endpointContract }
    direct := (all.direct.filter (fun entry => selected.contains entry.identity)).map admittedEntry
    groups := all.groups.filterMap fun group =>
      let members := (group.members.filter includes).map endpointContract
      if members.isEmpty then none else some { group with members := members }
    seeds := all.seeds.filter (fun seed => selected.contains seed.identity) }

def directPaths : List (String × String) :=
  ("status", "iwe_console_status") ::
    admittedEndpoints.filterMap (fun spec => match spec.route with
      | .workbench operation (some path) => some (path, operation)
      | _ => none)

def publicTool (spec : Contract) : Option RegistryTool :=
  match spec.owner, spec.route with
  | .workbench, .workbench operation _ => some ⟨operation, spec.owner, [spec.name], none⟩
  | .atomLifecycle, .internal => some ⟨spec.name, spec.owner, [spec.name], none⟩
  | _, _ => none

def publicTools : List RegistryTool := admittedEndpoints.filterMap publicTool

private def registryKey (tool : RegistryTool) : String × Component × List String :=
  (tool.publicName, tool.provider, tool.endpoints)

/-- Scope and caller admission derive a subset of the packaged registry. -/
def fitsAdmittedScope (tools : List RegistryTool) : Bool :=
  let expected := publicTools.map registryKey
  uniqueNames (tools.map (·.publicName)) && tools.all (fun tool => expected.contains (registryKey tool))

/-- Intersect prior Project and caller admission with the MCP tool set. -/
def callerRegistry (caller : Principal) (registry : ScopedToolRegistry) : ScopedToolRegistry :=
  if caller == .component .mcp then
    { registry with tools := registry.tools.filter fun tool =>
        [atom_lifecycle_create_update_atom.name, atom_lifecycle_change_atom_status.name,
          queryRun.name, queryPage.name].contains tool.publicName }
  else registry

def fitsRegistry (tools : List RegistryTool) : Bool :=
  fitsAdmittedScope tools && tools.length == publicTools.length

private def admittedToolDescriptor (tool : FormalToolDescriptor) : FormalToolDescriptor :=
  { tool with
    variants := tool.variants.map fun variant =>
      match admittedEndpoints.find? (fun spec => spec.owner == variant.provider && spec.name == variant.endpoint) with
      | some spec => { variant with input := spec.input, output := spec.output }
      | none => variant }

def admittedCatalogFor (access : PublicAccess) (registry : ScopedToolRegistry) :
    Option (ProjectReceipt × List FormalToolDescriptor) :=
  if fitsAdmittedScope registry.tools then
    (catalogFor access (callerRegistry access.caller registry)).map fun (project, tools) => (project, tools.map admittedToolDescriptor)
  else none

def admittedOpenApi (version : String) (registry : PackagedToolRegistry) : Option OpenApiBuildBasis :=
  if fitsRegistry registry.tools then
    (openApiBuildBasis version registry).map fun basis => { basis with tools := basis.tools.map admittedToolDescriptor }
  else none

def selectAdmittedTool (runtime : RuntimeState) (access : PublicAccess) (registry : ScopedToolRegistry)
    (route : InvocationRoute) (request : RequestedTool) (delegation : EndpointGrant) :
    Option SelectedTool := do
  if !fitsAdmittedScope registry.tools then none else
    let selected ← selectToolWithPaths directPaths runtime access
      (callerRegistry access.caller registry) route request delegation
    let contract := endpointContract selected.owner
    let args := match request.arguments with | .nullValue => .object [] | args => args
    if acceptsRequest contract args then
      some { selected with
        owner := contract
        request := if resultReader contract then
          { selected.request with arguments := deliveryArguments contract args }
        else selected.request }
    else none

/-- Apply this to Workspace Open/Get before the Console uses a fresh Beta Workspace. -/
def admitsWorkspace (body : Value) : Bool :=
  coherentWorkspaceReply body && (workbenchField body "views").any fun views =>
    match views with | .array [_] => true | _ => false

def validateOwnerReply (selected : SelectedTool) (reply : ReceivedOwnerReply) :
    Option ReceivedOwnerReply := do
  if !isAdmittedEndpoint selected.owner then none else
    let checked ← validateOwnerReplyEnvelope { selected with owner := endpointContract selected.owner } reply
    if [workspaceOpen.name, workspaceGet.name].contains selected.owner.name then
      match checked.reply with
      | .succeeded body => if admitsWorkspace body then some checked else none
      | _ => some checked
    else some checked

example : admittedEndpoints.length = 53 ∧ deferredEndpoints.length = 32 ∧
    (components.flatMap (fun c => (admittedComponentInventory c).seeds)).length = 1 := by decide
example : (admittedComponentInventory .workbench).groups.map (·.identity.name) =
    ["queries", "workspaces"] := by decide
example : directPaths.eraseDups.length = directPaths.length ∧
    directPaths.contains ("status", "iwe_console_status") ∧
    !directPaths.contains ("status", "workbench_status") ∧
    !directPaths.contains ("rebuild", "query_rebuild") ∧
    !directPaths.contains ("check", "query_check") := by decide

end Anechoic.Programmatic.Endpoint
