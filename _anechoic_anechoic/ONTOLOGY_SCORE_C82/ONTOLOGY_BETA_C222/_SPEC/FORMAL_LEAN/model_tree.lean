import model_manifests

namespace Anechoic.Model

open Lean Anechoic.RelationModel

structure ModelTreeEdge where
  child : String
  label : String
  parent : String
  relation : String

private def fact_edge (fact : ModelRelationFact) : ModelTreeEdge :=
  ⟨fact.source, (fact.source.splitOn "/").getLastD fact.source, fact.target, fact.relation.name⟩

private def property_address (ref : PropertyRef) : String :=
  String.intercalate "." (ref.node.toList.map NodeRef.name ++ ref.path)

private def property_edge (property : PropertyManifest) : List ModelTreeEdge :=
  let child := property_address property.ref
  let label := property.property.name
  match property.subject with
  | .owned (.node _) => []
  | .owned (.property owner) =>
    [⟨child, label, property_address owner, is_property_of.name⟩]
  | .global => [⟨child, label, anechoic_model.address, is_contained_by.name⟩]

private def node_property_edges (node : Node) : List ModelTreeEdge :=
  node.properties.map fun label =>
    ⟨property_address ⟨some node.ref, [label]⟩, label, node.ref.name, is_property_of.name⟩

private def model_tree_identity (root : Model) (parents : Std.HashMap String ModelTreeEdge)
    (child : String) : Except String (Name × Nat) := do
  let mut seen : Std.HashSet String := {}
  let mut current := child
  let mut labels := []
  for depth in [:parents.size + 1] do
    if current == root.address then
      return (labels.foldl Name.str (.str .anonymous root.name), depth)
    if seen.contains current then throw s!"Model parent cycle at {current}"
    seen := seen.insert current
    let some edge := parents[current]? | throw s!"Unknown Model parent {current} for {child}"
    if edge.label.trimAscii.isEmpty then throw s!"Empty Model name at {current}"
    labels := edge.label :: labels
    current := edge.parent
  throw s!"Model parent cycle from {child}"

def model_tree (root : Model) (edges : List ModelTreeEdge) : Except String Json := do
  let mut parents : Std.HashMap String ModelTreeEdge := {}
  for edge in edges do
    if edge.child == root.address || parents.contains edge.child then
      throw s!"Duplicate Model parent for {edge.child}"
    parents := parents.insert edge.child edge
  let root_node := Json.mkObj [
    ("id", .str root.address), ("label", .str root.name), ("tier", toJson (0 : Nat))]
  let mut nodes := #[root_node]
  let mut names := [.str .anonymous root.name]
  for edge in edges do
    let (name, tier) ← model_tree_identity root parents edge.child
    names := name :: names
    nodes := nodes.push (Json.mkObj [
      ("id", .str edge.child), ("label", .str edge.label), ("tier", toJson tier),
      ("parent", .str edge.parent), ("parent_relation", .str edge.relation)])
  if let some issue := model_qualified_name_validation.check names.reverse then throw issue
  return Json.mkObj [("root", .str root.address), ("nodes", .arr nodes)]

#guard (model_tree ⟨"Model", "Model"⟩ [
  ⟨"Graph", "Graph", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Carrier", "Carrier", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Graph/Node", "Node", "Graph", "IS_CONTAINED_BY"⟩,
  ⟨"Carrier/Node", "Node", "Carrier", "IS_CONTAINED_BY"⟩
]).isOk

#guard (match model_tree ⟨"Model", "Model"⟩ [
  ⟨"Graph", "Graph", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Graph/Node", "Node", "Graph", "IS_CONTAINED_BY"⟩,
  ⟨"Graph//Node", "Node", "Graph", "IS_NARROWER_THAN"⟩
] with
  | .error issue => issue.startsWith "Duplicate qualified Model name"
  | .ok _ => false)

private def verify_atom_schemas (edges : List ModelTreeEdge) (nodes : List Node)
    (properties : List PropertyManifest) : IO Nat := do
  let narrowing := edges.filter (fun edge => edge.relation == is_narrower_than.name)
  let mut pending : List (String × List String × List AtomRootProperty) := [(atom.ref.name, [], [])]
  let mut checked := 0
  for _ in [:narrowing.length + 1] do
    let (name, inherited_labels, inherited_roots) :: remaining := pending | break
    let local_labels := (nodes.find? (fun node => node.ref.name == name)).elim [] Node.properties
    let local_roots := properties.filterMap fun property =>
      if property.subject = .owned (.node ⟨name⟩) then some (atom_root_property property) else none
    let local_names := local_roots.map (·.label)
    let labels := inherited_labels ++ local_labels.filter (fun label => !inherited_labels.contains label)
    let roots := inherited_roots.filter (fun property => !local_names.contains property.label) ++ local_roots
    check_manifest_value atom_validation (labels, roots) name
    checked := checked + 1
    let children := narrowing.filterMap fun edge =>
      if edge.parent == name then some (edge.child, labels, roots) else none
    pending := remaining ++ children
  return checked

def verify_model_tree (facts : List ModelRelationFact) (manifests : List Manifest)
    (nodes : List Node) (properties : List PropertyManifest) : IO Unit := do
  for fact in facts do
    unless [is_contained_by.name, is_narrower_than.name].contains fact.relation.name do
      throw (IO.userError s!"{fact.source}: expected a direct Model parent relation")
  let direct_edges := (facts ++ manifests.map Manifest.parent_fact).map fact_edge
  let relation_edges := relation_catalog.map fun relation =>
    ⟨relation_parent.source ++ "/" ++ relation.name, relation.name,
      relation_parent.source, is_contained_by.name⟩
  for manifest in manifests do
    if let some issue := manifest_validation.check manifest then
      throw (IO.userError s!"{manifest.name}: {issue}")
  for node in nodes do
    unless direct_edges.any (fun edge => edge.child == node.ref.name) do
      throw (IO.userError s!"Node has no declared Model parent: {node.ref.name}")
  let edges := direct_edges ++ nodes.flatMap node_property_edges ++
    properties.flatMap property_edge ++ relation_edges
  match model_tree anechoic_model edges with
  | .error issue => throw (IO.userError issue)
  | .ok tree =>
    let atom_schemas ← verify_atom_schemas direct_edges nodes properties
    if let some path ← IO.getEnv "ANECHOIC_MODEL_TREE_OUTPUT" then
      IO.FS.writeFile path (tree.pretty ++ "\n")
    IO.println s!"PASS Model tree with {edges.length + 1} entries and {atom_schemas} inherited Atom schema checks"

end Anechoic.Model
