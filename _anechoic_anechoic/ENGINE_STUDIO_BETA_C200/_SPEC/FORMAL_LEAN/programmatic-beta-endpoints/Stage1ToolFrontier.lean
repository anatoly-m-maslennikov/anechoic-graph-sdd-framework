import EndpointAdmission
import ServiceRouting

namespace Anechoic.Programmatic.Endpoint.Stage1

def lifecycle_tool_names : List String :=
  [atom_lifecycle_create_update_atom.name, atom_lifecycle_change_atom_status.name]

def admits_tool (tool : RegistryTool) : Bool :=
  tool.provider == .atomLifecycle && lifecycle_tool_names.contains tool.publicName &&
    tool.endpoints == [tool.publicName]

def lifecycle_registry (registry : ScopedToolRegistry) : ScopedToolRegistry :=
  { registry with tools := registry.tools.filter admits_tool }

def complete_lifecycle_catalog (tools : List FormalToolDescriptor) : Bool :=
  tools.length == lifecycle_tool_names.length && lifecycle_tool_names.all fun name =>
    tools.any fun tool => tool.name == name && match tool.variants with
      | [variant] => variant.provider == .atomLifecycle && variant.endpoint == name
      | _ => false

def lifecycle_catalog (access : PublicAccess) (registry : ScopedToolRegistry) :
    Option (ProjectReceipt × List FormalToolDescriptor) := do
  let (project, tools) ← admittedCatalogFor access (lifecycle_registry registry)
  if complete_lifecycle_catalog tools then some (project, tools) else none

def select_lifecycle_tool (runtime : RuntimeState) (access : PublicAccess) (registry : ScopedToolRegistry)
    (request : RequestedTool) (delegation : EndpointGrant) : Option SelectedTool :=
  selectAdmittedTool runtime access (lifecycle_registry registry) .canonical request delegation

/-- C218 settles its file operations. The gateway checks the scoped public reply. -/
def settle_lifecycle_tool (selected : SelectedTool) (response : ReceivedOwnerReply) :
    Option ReceivedOwnerReply :=
  if selected.owner.owner == .atomLifecycle && lifecycle_tool_names.contains selected.owner.name then
    validateOwnerReplyEnvelope selected response
  else none

#guard
  let stage1 := publicTools.filter admits_tool
  stage1.length == 2 && lifecycle_tool_names.all (fun name => stage1.any (·.publicName == name))

#guard
  let name := atom_lifecycle_create_update_atom.name
  !admits_tool ⟨queryRun.name, .workbench, [queryRun.name], none⟩ &&
  !admits_tool ⟨name, .workbench, [name], none⟩ &&
  !admits_tool ⟨name, .atomLifecycle, [name, atom_lifecycle_change_atom_status.name], none⟩

end Anechoic.Programmatic.Endpoint.Stage1
