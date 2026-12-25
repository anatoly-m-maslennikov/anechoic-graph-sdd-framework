import EndpointAdmission

open Lean Anechoic.Programmatic Anechoic.Programmatic.Endpoint

private def endpoint_json (contract : Contract) : Json :=
  Json.mkObj [
    ("name", toJson contract.name),
    ("admitted", toJson (isAdmittedEndpoint contract))]

private def group_json (group : ApiGroupManifest) : Json :=
  Json.mkObj [
    ("name", toJson group.identity.name),
    ("endpoints", toJson (group.members.map endpoint_json))]

private def component_json (component : Component) : Json :=
  let entry := identity component
  let inventory := componentInventory component
  Json.mkObj [
    ("id", toJson entry.id),
    ("name", toJson entry.label),
    ("parent_id", toJson entry.parentId),
    ("component_ids", toJson ((children component).map componentId)),
    ("endpoints", toJson (inventory.direct.map (endpoint_json ∘ EndpointDeclaration.declaration))),
    ("api_groups", toJson (inventory.groups.map group_json)),
    ("bootstrap_seeds", toJson (inventory.seeds.map (·.identity.name)))]

def main : IO Unit := do
  unless topologyAgrees && components.all (isComplete ∘ componentInventory) do
    throw (IO.userError "Component topology or Endpoint inventory is incomplete")
  IO.println (Json.mkObj [
    ("root_id", toJson (componentId .programmaticBeta)),
    ("components", toJson (components.map component_json))]).pretty
