import BehaviorTraits.reply_correlation
import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

inductive ProjectRoots where
  | shared (selectedRoot : String)
  | pinned (mountedRoot hostRoot : String)
  deriving Repr

structure ProjectBinding where
  scope : Scope
  projectPrefix : String
  projectName : String
  roots : ProjectRoots
  deriving Repr

structure ProjectReceipt where
  projectPrefix : String
  instanceId : String
  deriving DecidableEq, Repr

def ProjectBinding.receipt (binding : ProjectBinding) : ProjectReceipt :=
  ⟨binding.projectPrefix, binding.scope.instanceId⟩

def acceptsRoot (binding : ProjectBinding) (root : Option String) : Bool :=
  match binding.roots, root with
  | .shared selected, some supplied => !selected.isEmpty && supplied == selected
  | .pinned .., none => true
  | .pinned mounted host, some supplied => !supplied.isEmpty && (supplied == mounted || supplied == host)
  | _, _ => false

structure PublicAccess where
  binding : ProjectBinding
  root : Option String
  instanceId : String
  caller : Principal
  ingressGrant : EndpointGrant
  registryRevision : String
  admittedBaseUrl : Option String := none
  deriving Repr

structure RegistryTool where
  publicName : String
  provider : Component
  endpoints : List String
  description : Option String := none
  deriving Repr

-- Formed from admitted Project metadata, Tool availability, and exposure policy.
structure ScopedToolRegistry where
  scope : Scope
  caller : Principal
  revision : String
  tools : List RegistryTool
  deriving Repr

def resolveProjectSelection (binding : ProjectBinding) (root : Option String)
    (caller : Principal) (grant : EndpointGrant) : Option (Scope × ProjectReceipt) :=
  if acceptsRoot binding root && !binding.projectPrefix.isEmpty && !binding.scope.instanceId.isEmpty &&
      admits project_selection grant binding.scope caller .apiBackend project_selection.name then
    some (binding.scope, binding.receipt)
  else none

def admitsPublicRoute (access : PublicAccess) (route : Contract) : Bool :=
  acceptsRoot access.binding access.root && !access.binding.projectPrefix.isEmpty && !access.instanceId.isEmpty &&
  access.instanceId == access.binding.scope.instanceId &&
  admits route access.ingressGrant access.binding.scope access.caller .apiBackend route.name

def matchesPublicTarget (entry : RegistryTool) (target : Contract) : Bool :=
  !retiredPublicTool entry.publicName && !retiredPublicTool target.name &&
  match target.owner, target.route with
  | .workbench, .workbench operation _ => operation == entry.publicName
  | .atomLifecycle, .internal =>
    entry.publicName == target.name &&
      [atom_lifecycle_create_update_atom.name, atom_lifecycle_change_atom_status.name].contains target.name
  | _, _ => false

structure BoundRegistryTool where
  metadata : RegistryTool
  variants : List Contract
  deriving Repr

def bindRegistryTool (entry : RegistryTool) : Option BoundRegistryTool := do
  if entry.endpoints.isEmpty || !(uniqueNames entry.endpoints) then none else
    let variants ← entry.endpoints.mapM fun endpoint => do
      let target ← findEndpoint entry.provider endpoint
      if matchesPublicTarget entry target then some target else none
    some ⟨entry, variants⟩

def bindToolFrontier (entries : List RegistryTool) : Option (List BoundRegistryTool) :=
  if uniqueNames (entries.map (·.publicName)) then entries.mapM bindRegistryTool else none

def readToolMetadata (access : PublicAccess) (registry : ScopedToolRegistry) : Option (List BoundRegistryTool) :=
  if registry.scope == access.binding.scope && registry.caller == access.caller &&
      !registry.revision.isEmpty && registry.revision == access.registryRevision then
    bindToolFrontier registry.tools
  else none

inductive InvocationRoute where
  | canonical | workbenchInterface (projectName : String) | workbenchAction (projectName action : String)
  deriving Repr

def bindingFor (route : InvocationRoute) : Contract :=
  match route with
  | .canonical => invoke_tool
  | _ => route_workbench

def acceptsCompatibilityWith (paths : List (String × String)) (route : InvocationRoute) (binding : ProjectBinding) (registered : RegistryTool) : Bool :=
  match route with
  | .canonical => true
  | .workbenchInterface projectName =>
    registered.provider == .workbench && projectName == binding.projectName
  | .workbenchAction projectName action =>
    registered.provider == .workbench && projectName == binding.projectName &&
    paths.contains (action, registered.publicName)

structure RequestedTool where
  name : String
  exchangeId : String
  arguments : Value
  sessionId : Option String
  publicBaseUrl : Option String
  deriving Repr

structure SelectedTool where
  binding : ProjectBinding
  owner : Contract
  caller : Principal
  request : RequestedTool
  foregroundReady : Bool
  deriving Repr

def selectToolWithPaths (paths : List (String × String)) (runtime : RuntimeState) (access : PublicAccess) (registry : ScopedToolRegistry)
    (route : InvocationRoute)
    (request : RequestedTool) (delegation : EndpointGrant) : Option SelectedTool := do
  if !(admitsPublicRoute access (bindingFor route)) || request.exchangeId.isEmpty ||
      request.publicBaseUrl != access.admittedBaseUrl then none else
    let tools ← readToolMetadata access registry
    let entry ← tools.find? (fun tool => tool.metadata.publicName == request.name)
    if !(acceptsCompatibilityWith paths route access.binding entry.metadata) then none else
      let target ← entry.variants.find? (fun variant => variant.name == delegation.endpoint)
      let args := match request.arguments with | .nullValue => .object [] | args => args
      let bound := access.binding.scope
      let scope : RuntimeScope := ⟨bound.project, bound.runtime, bound.instanceId⟩
      let ready := runtime.foregroundReadyFor scope
      if (ready || admitsStartupStatus runtime scope target args) &&
          admits target delegation bound (.component .apiBackend) entry.metadata.provider target.name &&
          acceptsRequest target args then
        some ⟨access.binding, target, access.caller, request, ready⟩
      else none

structure ReceivedOwnerReply where
  provider : Component
  endpoint : String
  exchangeId : String
  project : ProjectReceipt
  reply : Reply
  deriving Repr

private def matchesOwnerReplyEnvelope (selected : SelectedTool) (response : ReceivedOwnerReply) : Bool :=
  let replyMatches :=
    if selected.owner.owner == .atomLifecycle then
      (show FormalSpec.Api.ReplyObservation Reply from
        ⟨response.exchangeId, response.reply⟩).matches selected.request.exchangeId
    else response.exchangeId == selected.request.exchangeId
  (selected.foregroundReady ||
      (isWorkbenchStatus selected.owner && workbenchHealthRequested selected.request.arguments)) &&
      response.provider == selected.owner.owner && response.endpoint == selected.owner.name &&
      replyMatches &&
      response.project == selected.binding.receipt && acceptsReply selected.owner response.reply &&
      matchesWorkbenchReplyRequest selected.owner selected.request.arguments response.reply.payload &&
      response.reply.payload.all (fun body =>
        let statusMatches := if isWorkbenchStatus selected.owner then
          match workbenchText body "mode" with
          | some "live_index" => selected.foregroundReady
          | some "startup_snapshot" => !selected.foregroundReady
          | _ => true
        else true
        statusMatches && match workbenchText body "project_root" with
        | some root => selected.owner.owner != .workbench || acceptsRoot selected.binding (some root)
        | none => true)

/-- Checks a received envelope. Owner settlement evidence is checked at the owner boundary. -/
def validateOwnerReplyEnvelope (selected : SelectedTool) (response : ReceivedOwnerReply) : Option ReceivedOwnerReply :=
  if matchesOwnerReplyEnvelope selected response then some response else none

def consolePageBinding (route : Route) : Option (Component × String) :=
  if route == open_console.route || route == .http "GET" "/anechoic/workbench/{project_name}" then
    some (.iweConsole, open_console.name)
  else none

end Anechoic.Programmatic.Endpoint
