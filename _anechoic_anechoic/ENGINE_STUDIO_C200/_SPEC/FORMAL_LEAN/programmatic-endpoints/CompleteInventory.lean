import RuntimeEntries
import PipelineEntries
import ServiceEntries
import ConsoleEntries

namespace Anechoic.Programmatic.Endpoint

def apiGroup (name purpose : String) (members : List EndpointDeclaration) : ApiGroupManifest :=
  ⟨.workbench, name, purpose, members.map (·.declaration)⟩

def consoleGroups : List ApiGroupManifest := [
  apiGroup "queries" "Run and inspect SQL and its Results." consoleQueryEntries,
  apiGroup "workspaces" "Manage Workspaces and Views." consoleWorkspaceEntries,
  apiGroup "saved_sql" "Keep and retrieve named SQL definitions." consoleSavedEntries,
  apiGroup "query_logs" "Read retained query attempts." consoleLogEntries]

def endpointDeclarations : List EndpointDeclaration :=
  runtimeEntries ++ storageEntries ++ loaderEntries ++ processorEntries ++ toolEntries ++
    backendEntries ++ clientEntries ++ consoleQueryEntries ++ consoleWorkspaceEntries ++
    consoleSavedEntries ++ consoleLogEntries

structure CarrierProvenance where
  path : String
  atom_id : String
  revision : String
  sha256 : String

structure AuthoredEndpointManifest where
  source : String
  carrier_owner : String
  carrier : Option CarrierProvenance
  entry : EndpointIdentity

def checkAuthoredEndpointManifests (manifests : List AuthoredEndpointManifest)
    (complete : Bool := true) (settings : ProjectEndpointSettings := {}) : Except String Unit := do
  let carriers := manifests.map (·.source)
  unless carriers == carriers.eraseDups do
    throw "A Declared Package must name exactly one Endpoint"
  let expected := endpointDeclarations.map (·.identity) ++ (components.flatMap seedEntries).map (·.identity)
  let mut seen : List EndpointKey := []
  for manifest in manifests do
    let entry := manifest.entry.key
    unless settings.accepts manifest.entry do
      throw s!"{manifest.source}: Endpoint flow required by Project settings"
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
  let declared := inventory.direct.map (·.identity) ++ inventory.seeds.map (·.identity)
  (declared.map fun id => (id.owner, id.name)) ++
    (inventory.groups.map fun group => (group.owner, group.name)) ++
    inventory.groups.flatMap (·.members.map fun contract => (contract.owner, contract.name))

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
      group.owner == component &&
      !group.name.isEmpty && !group.purpose.isEmpty &&
      !group.members.isEmpty && group.members.length <= 15 && !group.solution.isEmpty) &&
    inventory.seeds.all (fun seed =>
      seed.identity.owner == component &&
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
    IO.println s!"{displayName component}: {inventory.direct.length} direct, {inventory.groups.map (fun group => (group.name, group.members.length))}, {inventory.seeds.length} Seed"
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
    (⟨owner ++ "/" ++ entry.name, owner,
      some ⟨owner ++ ".md", "AN-S-1", "1", "0"⟩,
      ⟨entry.owner, entry.name, some .service⟩⟩ : AuthoredEndpointManifest)
  match manifests with
  | [] => false
  | first :: rest =>
    let without_flow := { first with entry := { first.entry with flow := none } } :: rest
    (checkAuthoredEndpointManifests without_flow).isOk &&
      !(checkAuthoredEndpointManifests without_flow true ⟨true⟩).isOk &&
      (checkAuthoredEndpointManifests manifests true ⟨true⟩).isOk &&
      !(checkAuthoredEndpointManifests rest).isOk &&
      !(checkAuthoredEndpointManifests ({ first with source := "duplicate-entry" } :: manifests)).isOk &&
      !(checkAuthoredEndpointManifests
        (first :: rest.map fun manifest => { manifest with source := first.source })).isOk &&
      !(checkAuthoredEndpointManifests ({ first with carrier_owner := "C000" } :: rest)).isOk

end Anechoic.Programmatic.Endpoint
