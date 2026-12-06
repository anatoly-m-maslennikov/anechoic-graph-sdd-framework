import RuntimeEntries
import PipelineEntries
import ServiceEntries
import ConsoleEntries

namespace Anechoic.Programmatic.Endpoint

def apiGroup (name purpose : String) (members : List EndpointManifest) : ApiGroupManifest :=
  ⟨⟨.workbench, name, .apiGroup⟩, purpose, members.map (·.declaration)⟩

def consoleGroups : List ApiGroupManifest := [
  apiGroup "queries" "Run and inspect SQL and its Results." consoleQueryEntries,
  apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries,
  apiGroup "saved_sql" "Keep and retrieve named SQL definitions." consoleSavedEntries,
  apiGroup "query_logs" "Read retained query attempts." consoleLogEntries]

def endpointManifests : List EndpointManifest :=
  runtimeEntries ++ storageEntries ++ loaderEntries ++ processorEntries ++ toolEntries ++
    backendEntries ++ clientEntries ++ consoleQueryEntries ++ consoleWorkspaceEntries ++
    consoleSavedEntries ++ consoleLogEntries

structure SpecInventory where
  component : ComponentContract
  direct : List EndpointManifest
  groups : List ApiGroupManifest
  seeds : List SeedManifest

def componentInventory (component : Component) : SpecInventory :=
  ⟨componentContract component, endpointManifests.filter fun manifest =>
      manifest.identity.owner == component && component != .workbench,
    if component == .workbench then consoleGroups else [], seedEntries component⟩

def identityKeys (inventory : SpecInventory) : List (Component × String) :=
  let keys := inventory.direct.map (·.identity) ++ inventory.groups.map (·.identity) ++
    inventory.seeds.map (·.identity) ++
    inventory.groups.flatMap (·.members.map fun contract =>
      ⟨contract.owner, contract.name, EntryKind.endpoint⟩)
  keys.map fun id => (id.owner, id.name)

def isComplete (inventory : SpecInventory) : Bool :=
  let component := inventory.component.component
  let direct := inventory.direct.map (·.declaration)
  let grouped := inventory.groups.flatMap (·.members)
  let declared := direct ++ grouped
  checkedComponent inventory.component &&
    declared.length == (endpoints component).length &&
    declared.all (endpoints component).contains &&
    (endpoints component).all declared.contains &&
    identityKeys inventory == (identityKeys inventory).eraseDups &&
    direct.length + inventory.groups.length + inventory.seeds.length <= 15 &&
    inventory.groups.all (fun group =>
      group.identity.owner == component && group.identity.kind == .apiGroup &&
      !group.identity.name.isEmpty && !group.purpose.isEmpty &&
      !group.members.isEmpty && group.members.length <= 15 && !group.solution.isEmpty) &&
    inventory.seeds.all (fun seed =>
      seed.identity.owner == component && seed.identity.kind == .seed &&
      !seed.identity.name.isEmpty && !seed.purpose.isEmpty && !seed.solution.isEmpty)

def checkCompleteInventory : IO Unit := do
  unless endpointManifests.all (fun manifest =>
    !manifest.purpose.isEmpty && !manifest.solution.isEmpty && validContract manifest.declaration) do
    throw (IO.userError "Endpoint purpose, Solution or contract is missing")
  let declared := endpointManifests.map (·.declaration)
  unless allEndpoints.length == declared.length && allEndpoints.all declared.contains do
    throw (IO.userError "Endpoint Manifest inventory does not match the API")
  for component in components do
    let inventory := componentInventory component
    unless isComplete inventory do
      throw (IO.userError s!"Incomplete inventory for {displayName component}")
    IO.println s!"{displayName component}: {inventory.direct.length} direct, {inventory.groups.map (fun group => (group.identity.name, group.members.length))}, {inventory.seeds.length} Seed"
  IO.println s!"{components.length} Component identities, {declared.length} Endpoint Manifests, {consoleGroups.length} API groups, {(components.flatMap seedEntries).length} Seed."

example :
    let installed := InstalledFramework.mk "framework" "bootstrap" "schema" []
    let contract := seedContract bootstrapModelSeed installed
    admitsBootstrapSeed installed contract = true ∧
    admitsBootstrapSeed installed { contract with consumer := .implementationLoader } = false ∧
    admitsBootstrapSeed installed { contract with modelPin := "other" } = false ∧
    admitsBootstrapSeed installed { contract with sourceVersion := "other" } = false := by decide

#guard !isComplete { (componentInventory .projectModel) with
  seeds := [bootstrapModelSeed, bootstrapModelSeed] }

end Anechoic.Programmatic.Endpoint
