import ReleaseGatewayContracts
import ActiveEndpointSources

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCoverage

/-- Operator-required operations. Multiple operations can share one public tool. -/
def requiredOperations : List (String × Contract) :=
  [("query", ReleaseQuery.admittedQuery),
   ("create Atom", atom_lifecycle_create_update_atom),
   ("change Atom status", atom_lifecycle_change_atom_status),
   ("new Atom revision", atom_lifecycle_create_update_atom),
   ("copy Atom", atom_lifecycle_create_update_atom)]

def routeMatches (frontier : RegistryTool → Bool) (registry : List RegistryTool) (endpoint : Contract) : Bool :=
  (registry.filter fun tool => frontier tool && tool.publicName == endpoint.name).length == 1 &&
  registry.any (fun tool => frontier tool && tool.publicName == endpoint.name &&
    tool.provider == endpoint.owner && tool.endpoints == [endpoint.name])

def routeGaps (frontier : RegistryTool → Bool) (registry : List RegistryTool) : List (String × Contract) :=
  requiredOperations.filter fun (_, endpoint) => !routeMatches frontier registry endpoint

#guard !routeMatches admits_tool [] atom_lifecycle_create_update_atom
#guard !routeMatches (fun _ => true)
  [⟨queryRun.name, .atomLifecycle, [queryRun.name], none⟩] queryRun
#guard !routeMatches (fun _ => true)
  [⟨queryRun.name, .workbench, [queryRun.name], none⟩,
   ⟨queryRun.name, .workbench, [queryRun.name], none⟩] queryRun

def ownerAccess (endpoint : Contract) : Bool :=
  let target := ⟨componentId endpoint.owner, endpoint.name⟩
  ReleaseCandidate.releaseBackendAccess.calls.contains target &&
  ReleaseCandidate.releaseInvoke.calls.any (fun call => call.target == target) &&
  endpoint.callers.contains (.component .apiBackend)

def mcpAccess : Bool :=
  ReleaseCandidate.releaseMcpCatalog.calls.any (fun call => call.target == ⟨"C206", ReleaseCandidate.releaseCatalog.input.endpoint⟩) &&
  ReleaseCandidate.releaseMcpInvoke.calls.any (fun call => call.target == ⟨"C206", ReleaseCandidate.releaseInvoke.input.endpoint⟩) &&
  backend_tool_callers.permits (.component "C207")

def check : IO UInt32 := do
  let registry := activeEndpoints.filterMap publicTool
  let routes := routeGaps ReleaseCandidate.admitsTool registry
  let names := (registry.filter ReleaseCandidate.admitsTool).map (·.publicName)
  let exactCatalog := names.length == ReleaseCandidate.requiredNames.length &&
    ReleaseCandidate.requiredNames.all names.contains
  let calls := requiredOperations.filter fun (_, endpoint) => !ownerAccess endpoint
  for (operation, endpoint) in routes do
    IO.eprintln s!"RELEASE SPEC GAP: {operation} needs {endpoint.name} from {componentId endpoint.owner}; no exact admitted route"
  for (operation, endpoint) in calls do
    IO.eprintln s!"RELEASE SPEC GAP: {operation} needs C206 → {componentId endpoint.owner}/{endpoint.name} call permission"
  unless mcpAccess do IO.eprintln "RELEASE SPEC GAP: C207 → C206 catalog or invocation permission is missing"
  unless exactCatalog do IO.eprintln "RELEASE SPEC GAP: the Active catalog does not match the three MVP tool names"
  let passed := routes.isEmpty && calls.isEmpty && mcpAccess && exactCatalog
  if passed then
    IO.println "PASS release tool routes and calls (operation contracts, owner handoffs and effects are separate checks)"
  return if passed then 0 else 1

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCoverage

def main : IO UInt32 := Anechoic.Programmatic.Endpoint.Stage1.ReleaseCoverage.check
