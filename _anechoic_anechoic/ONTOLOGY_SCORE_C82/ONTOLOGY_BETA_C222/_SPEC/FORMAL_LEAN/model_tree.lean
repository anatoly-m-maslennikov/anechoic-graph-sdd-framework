import model_manifests
import stage2_validation

namespace Anechoic.Model

open Lean Anechoic.RelationModel

structure ModelTreeEdge where
  child : String
  label : String
  parent : String
  relation : String

private def fact_edge (fact : ModelRelationFact) : ModelTreeEdge :=
  let separator := if fact.relation.name == is_instance_of.name then "$" else "/"
  ⟨fact.source, (fact.source.splitOn separator).getLastD fact.source, fact.target, fact.relation.name⟩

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
  let mut label_owners : Std.HashMap String String :=
    ({} : Std.HashMap String String).insert root.name root.address
  let mut current := child
  let mut labels := []
  for depth in [:parents.size + 1] do
    if current == root.address then
      return (labels.foldl Name.str (.str .anonymous root.name), depth)
    if seen.contains current then throw s!"Model parent cycle at {current}"
    seen := seen.insert current
    let some edge := parents[current]? | throw s!"Unknown Model parent {current} for {child}"
    if edge.label.trimAscii.isEmpty then throw s!"Empty Model name at {current}"
    if let some other := label_owners[edge.label]? then
      throw s!"Repeated Model name '{edge.label}' on one parent chain at {other} and {current}"
    label_owners := label_owners.insert edge.label current
    labels := edge.label :: labels
    current := edge.parent
  throw s!"Model parent cycle from {child}"

private def relation_axis_values (relation : Relation) : List (String × String) :=
  ("Authority", relation.authority) :: relation.axes.filter (·.1 != "Authority")

private def axes_json (axes : List (String × String)) : Json :=
  Json.mkObj (axes.map (fun (name, value) => (name, Json.str value)))

def model_tree (root : Model) (edges : List ModelTreeEdge)
    (axis_values : Std.HashMap String (List (String × String)) := {})
    (reverses : Std.HashMap String RelationCounterpart := {})
    (spec_template_ids : Std.HashSet String := {}) : Except String Json := do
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
    let fields : List (String × Json) := [
      ("id", .str edge.child), ("label", .str edge.label), ("tier", toJson tier),
      ("parent", .str edge.parent), ("parent_relation", .str edge.relation)]
    let axes := (axis_values[edge.child]?).toList.map (fun values => ("axes", axes_json values))
    let pairing := (reverses[edge.child]?).toList.flatMap (fun reverse =>
      [("reverse_name", Json.str reverse.name),
       ("reverse_axes", axes_json (relation_axis_values reverse.source))])
    let kind := if spec_template_ids.contains edge.child then [("kind", Json.str "spec_atom_template")] else []
    nodes := nodes.push (Json.mkObj (fields ++ axes ++ pairing ++ kind))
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

private def rejects_repeated_ancestor (edges : List ModelTreeEdge) (name : String) : Bool :=
  match model_tree ⟨"Model", "Model"⟩ edges with
  | .error issue => issue.startsWith s!"Repeated Model name '{name}' on one parent chain"
  | .ok _ => false

#guard rejects_repeated_ancestor [
  ⟨"Model//Model", "Model", "Model", is_narrower_than.name⟩
] "Model"

#guard rejects_repeated_ancestor [
  ⟨"x", "x", "Model", is_contained_by.name⟩,
  ⟨"x//x", "x", "x", is_narrower_than.name⟩
] "x"

#guard rejects_repeated_ancestor [
  ⟨"leaf", "Atom", "middle", is_narrower_than.name⟩,
  ⟨"middle", "Example", "atom", is_narrower_than.name⟩,
  ⟨"atom", "Atom", "Model", is_contained_by.name⟩
] "Atom"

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

private def forest (tree : Json) (project_name : String)
    (project_model : Option Model) (project_edges : List ModelTreeEdge) : Except String Json := do
  let label ← tree.getObjValAs? String "root"
  let nodes ← tree.getObjValAs? (Array Json) "nodes"
  let some canonical := nodes[0]? | throw "Missing canonical root node"
  let name ← canonical.getObjValAs? String "label"
  let structure_name := project_name ++ " Structure"
  let roots : List (Stage2.RootDeclaration × String) :=
    [(⟨.canonical_model, name⟩, label), (⟨.project_structure, structure_name⟩, "ProjectStructure")] ++
      project_model.toList.map (fun model => (⟨.project_model, model.name⟩, model.address))
  Stage2.validate_roots project_name project_model.isSome (roots.map Prod.fst)
  let root_ids := roots.map Prod.snd
  let project_nodes ← match project_model with
    | none => pure #[]
    | some model => do
      let spec_template_ids := Std.HashSet.ofList (spec_templates.map (·.ref.name))
      let local_tree ← model_tree model project_edges (spec_template_ids := spec_template_ids)
      let local_nodes ← local_tree.getObjValAs? (Array Json) "nodes"
      pure (local_nodes.extract 1 local_nodes.size)
  let descendants := nodes.extract 1 nodes.size ++ project_nodes
  let mut ids := Std.HashSet.ofList root_ids
  for node in descendants do
    let id ← node.getObjValAs? String "id"
    if ids.contains id then throw s!"Duplicate Model forest identity {id}"
    ids := ids.insert id
  let root_nodes := roots.map fun (root, id) =>
    let kind := match root.kind with
      | .canonical_model => "canonical_model"
      | .project_structure => "project_structure"
      | .project_model => "project_model"
    Json.mkObj [("id", .str id), ("label", .str root.name), ("kind", .str kind), ("tier", toJson (0 : Nat))]
  return Json.mkObj [("roots", toJson root_ids),
    ("nodes", .arr (root_nodes.toArray ++ descendants))]

private def stage2_template_edges : List ModelTreeEdge :=
  let entity_group := spec_manifest_parent.source ++ "//Entity Manifest"
  let grouping := ⟨entity_group, "Entity Manifest", spec_manifest_parent.source, is_narrower_than.name⟩
  grouping :: (Stage2.model_templates ++ Stage2.project_templates ++ Stage2.ticket_templates).map
    (fun template =>
      let label := if template.id == "manifest" then "General Manifest"
        else String.intercalate " " ((template.id.splitOn "_").map String.capitalize)
      let parent := match template.scope with
        | .model =>
          if Stage2.entity_manifest_templates.contains template then
            entity_group else spec_manifest_parent.source
        | .project => spec_atom_parent.source
        | .ticket => Stage2.ticket_template_parent template
      ⟨parent ++ "//" ++ label, label, parent, is_narrower_than.name⟩)

private def stage2_tree_edges (edges : List ModelTreeEdge) : List ModelTreeEdge :=
  let old_entries := (spec_templates ++ ticket_templates ++ [workflow_template]).map (·.ref.name)
  let base := edges.filter fun edge =>
    edge.child != ticket_issue_parent.source && edge.child != ticket_asset_parent.source &&
      !old_entries.contains edge.child
  base ++ stage2_template_edges ++ edges.filter (·.child == ticket_asset_parent.source)

private def verify_axis_membership (facts : List ModelRelationFact) (axes : List AxisManifest) :
    Except String Unit := do
  let axis_classifier := axis.parent_fact.source
  let classifiers := [axis_classifier, meta_axis.parent_fact.source]
  let instances := facts.filter (fun fact => fact.relation.name == is_instance_of.name)
  for fact in instances do
    unless classifiers.contains fact.target &&
        is_instance_of.endpoints.any (fun pair =>
          pair.source.allowed_types.contains axis_classifier &&
          pair.target.allowed_types.contains fact.target) &&
        axes.any (fun axis => (axis_instance_parent axis fact.target).source == fact.source) do
      throw s!"{fact.source}: expected an Axis instance of its declared classifier"
  for axis in axes do
    unless instances.any (fun fact => (axis_instance_parent axis fact.target).source == fact.source) do
      throw s!"{axis.name}: expected an IS_INSTANCE_OF parent for the Axis"

#guard (verify_axis_membership [authority_parent, meta_axis.parent_fact, axis_obligatoriness_parent]
  [authority_axis, axis_obligatoriness]).isOk

#guard !(verify_axis_membership
  [({ meta_axis with parent_relation := is_instance_of }).parent_fact] []).isOk

#guard !(verify_axis_membership
  [⟨"Graph/Axis$Foreign", is_instance_of, axis.parent_fact.source⟩] []).isOk

#guard !(verify_axis_membership
  [⟨"Graph/Axis//Authority", is_narrower_than, axis.parent_fact.source⟩] [authority_axis]).isOk

private def relation_instance_edge (relation : Relation) (fact : ModelRelationFact) :
    Except String ModelTreeEdge := do
  unless fact.source == relation_instance_id relation && fact.target == relation_parent.source &&
      fact.relation.name == is_instance_of.name do
    throw s!"{relation.name}: expected an IS_INSTANCE_OF link to {relation_parent.source}"
  return fact_edge fact

#guard (relation_instance_edge contains_recursively contains_recursively_parent).isOk
#guard !(relation_instance_edge contains_recursively
  { contains_recursively_parent with relation := is_contained_by }).isOk
#guard !(relation_instance_edge contains_recursively
  { contains_recursively_parent with target := graph.name }).isOk
#guard !(relation_instance_edge is_recursively_contained_by.source contains_recursively_parent).isOk

private def relation_reverses (originals : List Relation) (counterparts : List RelationCounterpart) :
    Except String (Std.HashMap String RelationCounterpart) := do
  let original_ids := Std.HashSet.ofList (originals.map relation_instance_id)
  let mut names := Std.HashSet.ofList (originals.map (·.name))
  let mut reverses : Std.HashMap String RelationCounterpart := {}
  for counterpart in counterparts do
    unless original_ids.contains counterpart.model_id do
      throw s!"{counterpart.name}: expected a declared original Relation"
    if names.contains counterpart.name || reverses.contains counterpart.model_id then
      throw s!"{counterpart.name}: expected one distinct reverse name per Relation"
    names := names.insert counterpart.name
    reverses := reverses.insert counterpart.model_id counterpart
  return reverses

#guard (relation_reverses [contains_recursively] [is_recursively_contained_by]).isOk
#guard !(relation_reverses [is_contained_by] [is_recursively_contained_by]).isOk
#guard !(relation_reverses [contains_recursively, is_recursively_contained_by.source]
  [is_recursively_contained_by]).isOk

private def model_axis_values (facts : List ModelRelationFact) (manifests : List Manifest)
    (nodes : List Node) (properties : List PropertyManifest) (axes : List AxisManifest)
    (relations : List Relation) : Std.HashMap String (List (String × String)) :=
  Std.HashMap.ofList (
    (manifests.map fun manifest =>
      (manifest.parent_fact.source, [("Authority", manifest.axes.authority),
        ("Ontology Level", manifest.axes.ontology_level)])) ++
    (nodes.map fun node => (node.ref.name, [("Authority", node.authority)])) ++
    (properties.filterMap fun property => property.value.authority.map fun authority =>
      (property_address property.ref, [("Value Authority", authority)])) ++
    (axes.filterMap fun axis =>
      let parent := facts.find? fun fact =>
        fact.relation.name == is_instance_of.name &&
        (axis_instance_parent axis fact.target).source == fact.source
      parent.map fun fact =>
        (fact.source, [("Authority", axis.axes.authority), ("Obligatoriness", axis.axes.obligatoriness)])) ++
    (relations.map fun relation => (relation_instance_id relation, relation_axis_values relation)))

def verify_model_tree (facts : List ModelRelationFact) (manifests : List Manifest)
    (nodes : List Node) (properties : List PropertyManifest) (axes : List AxisManifest)
    (relations : List (Relation × ModelRelationFact)) (counterparts : List RelationCounterpart) : IO Unit := do
  let project_model := anechoic_project.project_model.map
    (fun model => (⟨model.name, model.address⟩ : Model))
  let (project_facts, parent_facts) := (facts ++ manifests.map Manifest.parent_fact).partition
    (fun fact => fact.relation.name == is_contained_by.name &&
      project_model.any (·.address == fact.target))
  for fact in parent_facts do
    unless [is_contained_by.name, is_narrower_than.name, is_instance_of.name].contains fact.relation.name do
      throw (IO.userError s!"{fact.source}: expected a direct Model parent relation")
  IO.ofExcept (verify_axis_membership parent_facts axes)
  let direct_edges := parent_facts.map fact_edge
  let relation_edges ← IO.ofExcept (relations.mapM (fun (relation, fact) => relation_instance_edge relation fact))
  let originals := relations.map Prod.fst
  let pairing ← IO.ofExcept (relation_reverses originals counterparts)
  for manifest in manifests do
    if let some issue := manifest_validation.check manifest then
      throw (IO.userError s!"{manifest.name}: {issue}")
  for node in nodes do
    unless direct_edges.any (fun edge => edge.child == node.ref.name) do
      throw (IO.userError s!"Node has no declared Model parent: {node.ref.name}")
  let edges := direct_edges ++ nodes.flatMap node_property_edges ++
    properties.flatMap property_edge ++ relation_edges
  let project_members := Std.HashSet.ofList (project_facts.map (·.source))
  let canonical_edges := (stage2_tree_edges edges).filter (fun edge => !project_members.contains edge.child)
  let axis_values := model_axis_values parent_facts manifests nodes properties axes originals
  match model_tree anechoic_model canonical_edges axis_values pairing with
  | .error issue => throw (IO.userError issue)
  | .ok tree =>
    let atom_schemas ← verify_atom_schemas direct_edges nodes properties
    let project_name := anechoic_project.project_name
    let tree ← IO.ofExcept (forest tree project_name project_model (project_facts.map fact_edge))
    if let some path ← IO.getEnv "ANECHOIC_MODEL_TREE_OUTPUT" then
      IO.FS.writeFile path (tree.pretty ++ "\n")
    IO.println s!"PASS Stage 2 Model tree and {atom_schemas} inherited Atom schema checks"

end Anechoic.Model
