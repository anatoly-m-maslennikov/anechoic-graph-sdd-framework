import ServiceRouting

namespace Anechoic.Programmatic.Endpoint

def acceptsCompatibility := acceptsCompatibilityWith bindingPaths

def selectTool := selectToolWithPaths bindingPaths

structure FormalToolVariant where
  provider : Component
  endpoint : String
  input : Input
  output : Shape
  deriving Repr

structure FormalToolDescriptor where
  name : String
  description : Option String
  variants : List FormalToolVariant
  deriving Repr

def formalToolDescriptor (entry : BoundRegistryTool) : FormalToolDescriptor :=
  ⟨entry.metadata.publicName, entry.metadata.description, entry.variants.map fun variant =>
    ⟨variant.owner, variant.name, variant.input, variant.output⟩⟩

def catalogFor (access : PublicAccess)
    (registry : ScopedToolRegistry) : Option (ProjectReceipt × List FormalToolDescriptor) :=
  if admitsPublicRoute access tool_catalog then
    (readToolMetadata access registry).map fun tools =>
      (access.binding.receipt, tools.map formalToolDescriptor)
  else none

structure PackagedToolRegistry where
  digest : String
  tools : List RegistryTool
  deriving Repr

structure OpenApiBuildBasis where
  frameworkVersion : String
  registryDigest : String
  tools : List FormalToolDescriptor
  deriving Repr

def openApiBuildBasis (frameworkVersion : String) (registry : PackagedToolRegistry) : Option OpenApiBuildBasis := do
  if frameworkVersion.isEmpty || registry.digest.isEmpty then none else
    let entries ← bindToolFrontier registry.tools
    some ⟨frameworkVersion, registry.digest, entries.map formalToolDescriptor⟩

def publicToolRoutes (client : Component) : Option (Route × Route) :=
  if publicToolProvider client == some .apiBackend then some (tool_catalog.route, invoke_tool.route)
  else none

structure WorkspaceReplyBinding where
  projectName : String
  workspaceUrl : String
  deriving Repr

/-- The HTTP presentation supplies the expected URL for the validated Workspace ID,
    using the admitted request context. The owner reply remains unchanged. -/
def validatesWorkspaceBinding (selected : SelectedTool) (response : ReceivedOwnerReply)
    (requestUrl : String → Option String) (metadata : WorkspaceReplyBinding) : Bool :=
  selected.owner.owner == .workbench &&
  [workspaceOpen.name, workspaceGet.name].contains selected.owner.name &&
  !metadata.projectName.isEmpty && metadata.projectName == selected.binding.projectName &&
  !metadata.workspaceUrl.isEmpty &&
  (validateOwnerReplyEnvelope selected response).any fun observed =>
    match observed.reply with
    | .succeeded body =>
      (workbenchText body "workspace_id").any fun id => requestUrl id == some metadata.workspaceUrl
    | _ => false

end Anechoic.Programmatic.Endpoint
