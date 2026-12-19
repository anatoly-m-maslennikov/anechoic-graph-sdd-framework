import RuntimeEntries
import PipelineEntries
import ServiceEntries
import ConsoleEntries

namespace Anechoic.Programmatic.Endpoint

def apiGroup (name purpose : String) (members : List EndpointDeclaration) : ApiGroupManifest :=
  ⟨⟨.workbench, name, .apiGroup⟩, purpose, members.map (·.declaration)⟩

def consoleGroups : List ApiGroupManifest := [
  apiGroup "queries" "Run and inspect SQL and its Results." consoleQueryEntries,
  apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries,
  apiGroup "saved_sql" "Keep and retrieve named SQL definitions." consoleSavedEntries,
  apiGroup "query_logs" "Read retained query attempts." consoleLogEntries]

def endpointDeclarations : List EndpointDeclaration :=
  runtimeEntries ++ storageEntries ++ loaderEntries ++ processorEntries ++ toolEntries ++
    backendEntries ++ clientEntries ++ consoleQueryEntries ++ consoleWorkspaceEntries ++
    consoleSavedEntries ++ consoleLogEntries

structure AuthoredEndpointManifest where
  source : String
  carrier_owner : String
  entry : EntryIdentity

def checkAuthoredEndpointManifests (manifests : List AuthoredEndpointManifest)
    (complete : Bool := true) : Except String Unit := do
  let carriers := manifests.map (·.source)
  unless carriers == carriers.eraseDups do
    throw "A Declared Package must name exactly one Endpoint"
  let expected := endpointDeclarations.map (·.identity) ++ (components.flatMap seedEntries).map (·.identity)
  let mut seen : List EntryIdentity := []
  for manifest in manifests do
    let entry := manifest.entry
    unless (identity entry.owner).id == manifest.carrier_owner do
      throw s!"{manifest.source}: Endpoint owner disagrees with the carrier"
    unless expected.contains entry do
      throw s!"{manifest.source}: unexpected Endpoint identity {reprStr entry}"
    if seen.contains entry then
      throw s!"{manifest.source}: duplicate Declared Package Manifest for {reprStr entry}"
    seen := entry :: seen
  if let some missing := expected.find? (fun entry => complete && !seen.contains entry) then
    throw s!"Missing Declared Package Manifest for {reprStr missing}"

structure SpecInventory where
  component : ComponentContract
  direct : List EndpointDeclaration
  groups : List ApiGroupManifest
  seeds : List SeedManifest

def componentInventory (component : Component) : SpecInventory :=
  ⟨componentContract component, endpointDeclarations.filter fun manifest =>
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
  unless endpointDeclarations.all (fun manifest =>
    !manifest.purpose.isEmpty && !manifest.solution.isEmpty && validContract manifest.declaration) do
    throw (IO.userError "Endpoint purpose, Solution or contract is missing")
  let declared := endpointDeclarations.map (·.declaration)
  unless allEndpoints.length == declared.length && allEndpoints.all declared.contains do
    throw (IO.userError "Endpoint declaration inventory does not match the API")
  for component in components do
    let inventory := componentInventory component
    unless isComplete inventory do
      throw (IO.userError s!"Incomplete inventory for {displayName component}")
    IO.println s!"{displayName component}: {inventory.direct.length} direct, {inventory.groups.map (fun group => (group.identity.name, group.members.length))}, {inventory.seeds.length} Seed"
  IO.println s!"{components.length} Component identities, {declared.length} Endpoint declarations, {consoleGroups.length} API groups, {(components.flatMap seedEntries).length} Seed."

example :
    let installed := InstalledFramework.mk "framework" "bootstrap" "schema" []
    let contract := seedContract bootstrapModelSeed installed
    admitsBootstrapSeed installed contract = true ∧
    admitsBootstrapSeed installed { contract with consumer := .implementationLoader } = false ∧
    admitsBootstrapSeed installed { contract with modelPin := "other" } = false ∧
    admitsBootstrapSeed installed { contract with sourceVersion := "other" } = false := by decide

#guard !isComplete { (componentInventory .projectModel) with
  seeds := [bootstrapModelSeed, bootstrapModelSeed] }

#guard
  let entries := endpointDeclarations.map (·.identity) ++ (components.flatMap seedEntries).map (·.identity)
  let manifests := entries.map fun entry =>
    let owner := (identity entry.owner).id
    (⟨owner ++ "/" ++ entry.name, owner, entry⟩ : AuthoredEndpointManifest)
  match manifests with
  | [] => false
  | first :: rest =>
    (checkAuthoredEndpointManifests manifests).isOk &&
      !(checkAuthoredEndpointManifests rest).isOk &&
      !(checkAuthoredEndpointManifests ({ first with source := "duplicate-entry" } :: manifests)).isOk &&
      !(checkAuthoredEndpointManifests
        (first :: rest.map fun manifest => { manifest with source := first.source })).isOk &&
      !(checkAuthoredEndpointManifests ({ first with carrier_owner := "C000" } :: rest)).isOk

end Anechoic.Programmatic.Endpoint
