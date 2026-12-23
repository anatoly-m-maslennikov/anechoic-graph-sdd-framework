import entity_validation
import stage2_validation

namespace Anechoic.Model

open Lean Anechoic.RelationModel

structure ModelTreeEdge where
  child : String
  label : String
  parent : String
  relation : String

structure ModelTreeRoot where
  model : Model
  kind : Stage2.RootKind

private def fact_edge (fact : ModelRelationFact) : ModelTreeEdge :=
  ⟨fact.source, model_parent_label fact.source fact.relation.name, fact.target, fact.relation.name⟩

private def property_address (ref : PropertyRef) : String :=
  String.intercalate "." (ref.node.toList.map NodeRef.name ++ ref.path)

private def property_edge (property : PropertyDeclaration) : List ModelTreeEdge :=
  let child := property_address property.ref
  let label := property.property.name
  match property.subject with
  | .owned (.node owner) =>
    [⟨child, label, owner.name, is_property_of.name⟩]
  | .owned (.property owner) =>
    [⟨child, label, property_address owner, is_property_of.name⟩]
  | .global => [⟨child, label, anechoic_model.address, is_contained_by.name⟩]

private def ordered_property_edges (nodes : List Node) (properties : List PropertyDeclaration) :
    Except String (List ModelTreeEdge) :=
  match order_property_catalog properties with
  | .error issue => .error issue
  | .ok ordered => do
    for node in nodes do
      let roots := ordered.filterMap fun property =>
        if property.subject == .owned (.node node.ref) then some property.property.name else none
      unless roots.isPerm node.properties do
        throw s!"{node.ref.name}: root Property chain {roots} disagrees with {node.properties}"
    return ordered.flatMap property_edge

private def model_tree_identity (roots : Std.HashMap String Model) (parents : Std.HashMap String ModelTreeEdge)
    (child : String) : Except String (Name × Nat) := do
  let mut seen : Std.HashSet String := {}
  let mut label_owners : Std.HashMap String String := {}
  let mut current := child
  let mut labels := []
  for depth in [:parents.size + 1] do
    if let some root := roots[current]? then
      let _ ← record_model_chain_name label_owners root.name current
      return (labels.foldl Name.str (.str .anonymous root.name), depth)
    if seen.contains current then throw s!"Model parent cycle at {current}"
    seen := seen.insert current
    let some edge := parents[current]? | throw s!"Unknown Model parent {current} for {child}"
    if edge.label.trimAscii.isEmpty then throw s!"Empty Model name at {current}"
    label_owners ← record_model_chain_name label_owners edge.label current
    labels := edge.label :: labels
    current := edge.parent
  throw s!"Model parent cycle from {child}"

private def axis_value_decision (axis : AxisDeclaration) (value : String) :
    Decidable ((axis_assignment_validation axis).check (some value)) := by
  obtain ⟨_, _, rule, _⟩ := axis
  cases rule with
  | none => exact isTrue trivial
  | some rule =>
    cases rule with
    | open_list => exact inferInstanceAs (Decidable (value ∈ ([] : List String)))
    | closed_list values => exact inferInstanceAs (Decidable (value ∈ values))
    | predicate _ decision _ => exact decision value

private def validate_axis_value (axes : List AxisDeclaration) (label kind : String)
    (subjects : List String) (name value : String) : Except String Unit := do
  let declared := axes.filter (·.name == name)
  if declared.isEmpty then throw s!"{label}: unknown Axis {name}"
  let applicable := declared.filter fun axis => axis.applies_to.all fun allowed => subjects.any allowed.contains
  if applicable.isEmpty then throw s!"{label}: Axis {name} does not apply to this {kind}"
  unless applicable.any (fun axis => @decide _ (axis_value_decision axis value)) do
    throw s!"{label}: Axis {name} refuses value {value}"

def validate_relation_in_model (axes : List AxisDeclaration) (relation : Relation) :
    Except String Unit := do
  if let some issue := relation_declaration_validation.check relation then throw issue
  for (name, value) in relation.axes do
    validate_axis_value axes relation.name "Relation" [relation_classifier, relation_model_id relation] name value

#guard (validate_relation_in_model [functional_axis, transitive_axis]
  { has_axis_value with axes := [("Functional", "no"), ("Transitive", "yes")] }).isOk
#guard !(validate_relation_in_model [functional_axis]
  { has_axis_value with axes := [("Functional", "sometimes")] }).isOk
#guard !(validate_relation_in_model [control_flow_axis]
  { has_axis_value with axes := [("Control Flow", "Declarative")] }).isOk
#guard (validate_relation_in_model [
    { functional_axis with
      name := "Project Class"
      rule := some (.predicate (fun value => value = "custom") (fun _ => inferInstance)) }]
  { has_axis_value with axes := [("Project Class", "custom")] }).isOk
#guard (relation_declaration_validation.check
  { has_axis_value with axes := [("Functional", "no"), ("Functional", "yes")] }).isSome

#guard (relation_declaration_validation.check
  { is_contained_by with axes := [("Authority", "Derived")] }).isSome
#guard
  let declared := { is_contained_by with axes := [("Authority", "SSOT")] }
  let inverse := { contains with original := declared }
  (validate_relation_in_model [authority_axis] declared).isOk &&
    (counterpart_declaration_validation.check inverse).isNone &&
    inverse.source.authority == "Derived" && !inverse.source.axes.any (·.1 == "Authority")

#guard (relation_declaration_validation.check { is_child_of with name := "is_child_of" }).isSome
#guard (relation_declaration_validation.check { imports with name := "IMPORTS" }).isSome
#guard (relation_declaration_validation.check { is_child_of with name := "IS__CHILD" }).isSome
#guard (counterpart_declaration_validation.check { contains with name := "CONTAINS" }).isSome

private def relation_type_order_sample (sources targets : List String)
    (referenceForm : Option String := none) : EndpointPair :=
  ⟨{ level := .model_entities, allowed_types := sources },
   { level := .model_entities, allowed_types := targets, reference_form := referenceForm }⟩

#guard (relation_declaration_validation.check { has_axis_value with endpoints := [
  relation_type_order_sample ["Actor", "Node"] ["Property", "Relation"],
  relation_type_order_sample ["Node", "Actor"] ["Relation", "Property"]] }).isSome
#guard (relation_declaration_validation.check { has_axis_value with endpoints := [
  relation_type_order_sample ["Actor", "Node"] ["Property"],
  relation_type_order_sample ["Node", "Actor"] ["Property"] (some "model_id")] }).isNone

private def relation_axis_values (relation : Relation) : List (String × String) :=
  ("Authority", relation.authority) :: relation.axes.filter (·.1 != "Authority")

private def axes_json (axes : List (String × String)) : Json :=
  Json.mkObj (axes.map (fun (name, value) => (name, Json.str value)))

private def endpoint_json (axes : List AxisDeclaration) (relation : String) (side : EndpointSide)
    (endpoint : Endpoint) (classify : String → InstanceDomain) : Except String Json := do
  let axis := match side with
    | .source => source_domain_axis
    | .target => target_domain_axis
  let domains := endpoint.possible_domains classify
  for domain in domains do
    validate_axis_value axes relation "Relation endpoint" [side.axis_subject] axis.name domain
  let level := match endpoint.level with
    | .metamodel_entities => "metamodel_entities"
    | .model_entities => "model_entities"
    | .instances => "instances"
    | .model_entities_or_instances => "model_entities_or_instances"
  return Json.mkObj [("level", toJson level), ("allowed_types", toJson endpoint.allowed_types),
    ("reference_form", toJson endpoint.reference_form), ("domains", toJson domains)]

private def relation_pairs_json (axes : List AxisDeclaration) (classify : String → InstanceDomain)
    (relation : Relation) : Except String Json := do
  let pairs ← relation.endpoints.mapM fun pair => do
    let source ← endpoint_json axes relation.name .source pair.source classify
    let target ← endpoint_json axes relation.name .target pair.target classify
    return Json.mkObj [("source", source), ("target", target)]
  return toJson pairs

private def template_instance_domain (template : Stage2.Template) : InstanceDomain :=
  match template.scope with
  | .project => .spec
  | .ticket => .ticket
  | .model | .project_config => .generic

private def relation_endpoint_fields (edges : List ModelTreeEdge)
    (templates : Std.HashMap String Stage2.Template) (axes : List AxisDeclaration) (originals : List Relation)
    (reverses : Std.HashMap String RelationCounterpart) :
    Except String (Std.HashMap String (List (String × Json))) := do
  let parents := Std.HashMap.ofList (edges.map fun edge => (edge.child, (edge.parent, edge.relation)))
  let classify := instance_endpoint_domain parents (fun id => templates[id]?.map template_instance_domain)
  let fields ← originals.mapM fun original => do
    let id := relation_model_id original
    let forward ← relation_pairs_json axes classify original
    let reverse ← reverses[id]?.toList.mapM fun counterpart => do
      return ("reverse_endpoint_pairs", ← relation_pairs_json axes classify counterpart.source)
    return (id, ("endpoint_pairs", forward) :: reverse)
  return Std.HashMap.ofList fields

example (counterpart : RelationCounterpart) (classify : String → InstanceDomain) :
    counterpart.source.endpoints.map (fun pair =>
      (pair.source.possible_domains classify, pair.target.possible_domains classify)) =
    counterpart.original.endpoints.map (fun pair =>
      (pair.target.possible_domains classify, pair.source.possible_domains classify)) := by
  simp [RelationCounterpart.source, List.map_map, Function.comp_def]

section

private def domain_test_parents : Std.HashMap String (String × String) :=
  Std.HashMap.ofList ([spec_atom_parent, ticket_atom_parent, project_config_atom_parent,
    realization_parent, realization_structure_parent, package_parent,
    ⟨"Deep Ticket", is_narrower_than, ticket_atom_parent.source⟩,
    ⟨"Stored near Ticket", is_contained_by, ticket_atom_parent.source⟩].map
      fun fact => (fact.source, (fact.target, fact.relation.name)))

private def test_domain := instance_endpoint_domain domain_test_parents (fun _ => none)

#guard ["Deep Ticket", "Stored near Ticket", spec_atom_family.node_ref.name, package.ref.name,
    project_config_atom_family.node_ref.name, spec_atom_family.node_ref.name ++ "//Unresolved"].map test_domain ==
  [.ticket, .generic, .spec, .realization, .generic, .generic]

#guard (⟨.model_entities_or_instances, [project_config_atom_family.node_ref.name], none⟩ : Endpoint).possible_domains
  test_domain == ["Model", "Instance"]

#guard (⟨.instances, [ticket_atom_family.node_ref.name, package.ref.name, "Unknown"], none⟩ : Endpoint).possible_domains
  test_domain == ["Instance", "Realization", "Ticket"]

#guard is_instance_of.endpoints.map (fun pair =>
    (pair.source.possible_domains test_domain, pair.target.possible_domains test_domain)) ==
  [(["Instance"], ["Model"])]

#guard is_child_of.endpoints.map (fun pair =>
    (pair.source.possible_domains test_domain, pair.target.possible_domains test_domain)) ==
  [(["Instance"], ["Instance"]), (["Instance"], ["Instance"]), (["Realization"], ["Realization"])]

#guard (relation_pairs_json [source_domain_axis, target_domain_axis] test_domain is_instance_of).isOk
#guard !(relation_pairs_json [source_domain_axis] test_domain is_instance_of).isOk
#guard !(relation_pairs_json [source_domain_axis,
  { target_domain_axis with applies_to := source_domain_axis.applies_to }] test_domain is_instance_of).isOk
#guard !(relation_pairs_json [source_domain_axis,
  { target_domain_axis with rule := some (.closed_list ["Ticket"]) }] test_domain is_instance_of).isOk
#guard !(validate_relation_in_model [source_domain_axis]
  { is_child_of with axes := [(source_domain_axis.name, "Ticket")] }).isOk

end

private def cardinality_json (bounds : Cardinality) : Json :=
  Json.mkObj [("minimum", toJson bounds.minimum), ("maximum", toJson bounds.maximum)]

private def value_constraints_json (occurrences : Cardinality) (format : Name)
    (values : Cardinality) : Json :=
  Json.mkObj [("cardinality", cardinality_json occurrences), ("value_format", toJson format.toString),
    ("value_cardinality", cardinality_json values)]

def model_tree (roots : List ModelTreeRoot) (edges : List ModelTreeEdge)
    (axis_values : Std.HashMap String (List (String × String)) := {})
    (reverses : Std.HashMap String RelationCounterpart := {})
    (templates : Std.HashMap String Stage2.Template := {})
    (notations : Json := Json.mkObj [])
    (value_constraints : Std.HashMap String Json := {})
    (endpoint_fields : Std.HashMap String (List (String × Json)) := {}) : Except String Json := do
  let models := Std.HashMap.ofList (roots.map fun root => (root.model.address, root.model))
  unless models.size == roots.length do throw "Duplicate Model root identity"
  let mut parents : Std.HashMap String ModelTreeEdge := {}
  for edge in edges do
    if models.contains edge.child || parents.contains edge.child then
      throw s!"Duplicate Model parent for {edge.child}"
    parents := parents.insert edge.child edge
  let mut nodes := (roots.map fun root =>
    let kind := match root.kind with
      | .canonical_model => "canonical_model"
      | .project_structure => "project_structure"
      | .project_model => "project_model"
    Json.mkObj [("id", .str root.model.address), ("label", .str root.model.name),
      ("kind", .str kind), ("tier", toJson (0 : Nat))]).toArray
  let mut names := roots.map fun root => Name.str .anonymous root.model.name
  for edge in edges do
    let (name, tier) ← model_tree_identity models parents edge.child
    names := name :: names
    let fields : List (String × Json) := [
      ("id", .str edge.child), ("label", .str edge.label), ("tier", toJson tier),
      ("parent", .str edge.parent), ("parent_relation", .str edge.relation)]
    let template := templates[edge.child]?
    let values := axis_values[edge.child]?
    let assignments := match template.bind (·.control_flow) with
      | none => values
      | some flow => some (values.getD [] ++ [(control_flow_axis.name, flow)])
    let axes := assignments.toList.map (fun entries => ("axes", axes_json entries))
    let constraints := (value_constraints[edge.child]?).toList.map (fun value => ("value_constraints", value))
    let pairing := (reverses[edge.child]?).toList.flatMap (fun reverse =>
      [("reverse_name", Json.str reverse.name),
       ("reverse_axes", axes_json (relation_axis_values reverse.source))])
    let template_fields := template.toList.flatMap fun template =>
      let (kind, label) := match template.scope with
        | .model => ("model_declaration_template", "Model Declaration Template")
        | .project => ("spec_atom_template", "Spec Atom Template")
        | .ticket => ("ticket_atom_template", "Ticket Atom Template")
        | .project_config => ("project_config_atom_template", "Project Config Atom Template")
      [("kind", Json.str kind), ("kind_label", Json.str label), ("template_id", Json.str template.id)] ++
        template.filename_code.toList.map (fun code => ("filename_code", .str code)) ++
        template.governing_component_id.toList.map (fun id => ("governing_component_id", .str id)) ++
        template.viewpoint_branch.toList.map (fun branch =>
          ("viewpoint_branch", Json.mkObj [("root", .str branch.root), ("aliases", toJson branch.aliases)]))
    nodes := nodes.push (Json.mkObj (fields ++ axes ++ constraints ++ pairing ++
      (endpoint_fields[edge.child]?).getD [] ++ template_fields))
  if let some issue := model_qualified_name_validation.check names.reverse then throw issue
  return Json.mkObj [("roots", toJson (roots.map (·.model.address))), ("nodes", .arr nodes),
    ("parent_notations", notations)]

private def test_roots : List ModelTreeRoot := [⟨⟨"Model", "Model"⟩, .canonical_model⟩]

#guard (model_tree test_roots [fact_edge ⟨"New Model Entry", is_contained_by, "Model"⟩]).isOk
#guard !(model_tree test_roots [fact_edge ⟨"New Model Entry", is_contained_by, "Unknown parent"⟩]).isOk

private def declared_model_child (relation : Relation) : Declaration :=
  ⟨"Child", "Model", relation, ⟨"SSOT", "Model"⟩⟩

#guard [is_contained_by, is_child_of, is_narrower_than].all fun relation =>
  let manifest := declared_model_child relation
  let edge := fact_edge manifest.parent_fact
  (declaration_validation.check manifest).isNone && edge.label == manifest.name &&
    (model_tree test_roots [edge]).isOk

#guard [is_contained_by, is_child_of, is_narrower_than].map
  (fun relation => (declared_model_child relation).parent_fact.source) ==
  ["Model/Child", "Model is_parent_of Child", "Model//Child"]

#guard !(model_tree test_roots ([is_contained_by, is_child_of].map
  (fun relation => fact_edge (declared_model_child relation).parent_fact))).isOk
#guard (declaration_validation.check
  { declared_model_child is_child_of with name := "Repeated is_parent_of separator" }).isSome

#guard (model_tree test_roots [
  ⟨"Graph", "Graph", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Carrier", "Carrier", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Graph/Node", "Node", "Graph", "IS_CONTAINED_BY"⟩,
  ⟨"Carrier/Node", "Node", "Carrier", "IS_CONTAINED_BY"⟩
]).isOk

#guard (match model_tree test_roots [
  ⟨"Graph", "Graph", "Model", "IS_CONTAINED_BY"⟩,
  ⟨"Graph/Node", "Node", "Graph", "IS_CONTAINED_BY"⟩,
  ⟨"Graph//Node", "Node", "Graph", "IS_NARROWER_THAN"⟩
] with
  | .error issue => issue.startsWith "Duplicate qualified Model name"
  | .ok _ => false)

private def rejects_repeated_ancestor (edges : List ModelTreeEdge) (name : String) : Bool :=
  match model_tree test_roots edges with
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
    (properties : List PropertyDeclaration) : IO Nat := do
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

private def model_roots : List ModelTreeRoot :=
  [⟨anechoic_model, .canonical_model⟩,
    ⟨⟨anechoic_project.project_name ++ " Structure", "ProjectStructure"⟩, .project_structure⟩] ++
    anechoic_project.project_model.toList.map (fun model => ⟨⟨model.name, model.address⟩, .project_model⟩)

private def template_edges (facts : List ModelRelationFact) (templates : List Stage2.Template)
    (compatibility_templates : List AtomTemplate) (axes : List AxisDeclaration) : Except String (List ModelTreeEdge) := do
  let compatibility_ids := Std.HashSet.ofList (compatibility_templates.map (·.ref.name))
  let current_facts := facts.filter fun fact => !compatibility_ids.contains fact.source
  let template_ids := Std.HashSet.ofList (templates.map (·.address))
  unless template_ids.size == templates.length do throw "Duplicate Template identity"
  let edges ← templates.mapM fun template => do
    if let some flow := template.control_flow then
      validate_axis_value axes template.name "Node" [node_parent.source, template.address] control_flow_axis.name flow
    match current_facts.filter (·.source == template.address) with
    | [] => pure ()
    | [fact] =>
      unless fact.target == template.parent && fact.relation.name == template.parent_relation do
        throw s!"{template.address}: Template placement conflicts with its Model parent"
    | _ => throw s!"{template.address}: duplicate Model parent for Template"
    pure ⟨template.address, template.name, template.parent, template.parent_relation⟩
  return (current_facts.filter fun fact => !template_ids.contains fact.source).map fact_edge ++ edges

private def test_template : Stage2.Template :=
  { id := "new_rule", scope := .project, sections := ["Rule"], name := "New Rule",
    address := "Project/New Rule", parent := "Project", parent_relation := is_contained_by.name }

#guard (match template_edges [] [test_template] [] [] with
  | .ok [edge] => edge.label == test_template.name && edge.parent == test_template.parent &&
      edge.relation == test_template.parent_relation
  | _ => false)

#guard !(template_edges [⟨test_template.address, is_narrower_than, "Project"⟩] [test_template] [] []).isOk

#guard
  let template := { test_template with control_flow := some "Imperative" }
  let check := fun axes => template_edges [] [template] [] axes
  (check [control_flow_axis]).isOk && !(check []).isOk &&
    !(check [{ control_flow_axis with applies_to := some [relation_classifier] }]).isOk &&
    !(check [{ control_flow_axis with rule := some (.closed_list ["Declarative"]) }]).isOk &&
    !(template_edges [] [{ template with control_flow := some "imperative" }] [] [control_flow_axis]).isOk

private def parent_notations (originals : List Relation)
    (reverses : Std.HashMap String RelationCounterpart) : Json :=
  Json.mkObj (originals.filterMap fun original => do
    let direct := original.short_notations.find?
      (fun entry => entry.context == .canonical && entry.operand_order == .target_then_source)
    let inverse := (reverses[relation_model_id original]?).bind (fun counterpart =>
      counterpart.short_notations.find?
        (fun entry => entry.context == .canonical && entry.operand_order == .source_then_target))
    let entry ← direct.orElse (fun _ => inverse)
    pure (original.name, .str entry.symbol))

private def admits_instantiation (source_kind target_kind : String) : Bool :=
  is_instantiation_of.endpoints.any fun pair =>
    pair.source.level == .model_entities && pair.target.level == .metamodel_entities &&
    pair.source.allowed_types.contains source_kind && pair.target.allowed_types.contains target_kind

#guard admits_instantiation "Graph/Node" "Graph/Node"
#guard admits_instantiation "Graph/Axis" "Graph/Axis//Meta Axis"
#guard !admits_instantiation "Graph/Node" "Property"

private def verify_axis_membership (facts : List ModelRelationFact) (axes : List AxisDeclaration) :
    Except String Unit := do
  let axis_classifier := axis.parent_fact.source
  let instantiations := facts.filter (fun fact => fact.relation.name == is_instantiation_of.name)
  for fact in instantiations do
    unless is_instantiation_of.same_ssot_definition fact.relation &&
        admits_instantiation axis_classifier fact.target &&
        axes.any (fun axis => (axis_model_parent axis fact.target).source == fact.source) do
      throw s!"{fact.source}: expected an Axis instantiation of its declared classifier"
  for axis in axes do
    unless instantiations.any (fun fact => (axis_model_parent axis fact.target).source == fact.source) do
      throw s!"{axis.name}: expected an IS_INSTANTIATION_OF parent for the Axis"

private def axis_at_parent (axes : List AxisDeclaration) (fact : ModelRelationFact) : Option AxisDeclaration :=
  if fact.relation.name == is_instantiation_of.name then
    axes.find? (fun axis => (axis_model_parent axis fact.target).source == fact.source)
  else none

#guard (verify_axis_membership [authority_parent, meta_axis.parent_fact, axis_obligatoriness_parent]
  [authority_axis, axis_obligatoriness]).isOk

#guard !(verify_axis_membership
  [({ meta_axis with parent_relation := is_instantiation_of }).parent_fact] []).isOk

#guard !(verify_axis_membership
  [⟨"Graph/Axis///Foreign", is_instantiation_of, axis.parent_fact.source⟩] []).isOk

#guard !(verify_axis_membership
  [⟨"Graph/Axis//Authority", is_narrower_than, axis.parent_fact.source⟩] [authority_axis]).isOk

private def relation_declaration_edge (relation : Relation) (fact : ModelRelationFact) :
    Except String ModelTreeEdge := do
  unless fact.source == relation_model_id relation && fact.target == relation_parent.source &&
      is_instantiation_of.same_ssot_definition fact.relation &&
      admits_instantiation relation_classifier fact.target do
    throw s!"{relation.name}: expected an IS_INSTANTIATION_OF link to {relation_parent.source}"
  return fact_edge fact

private def counterfeit_instantiation : Relation :=
  { is_instantiation_of with definition := .from_evidence "Model validator fixture" }

#guard !(verify_axis_membership
  [{ authority_parent with relation := counterfeit_instantiation }] [authority_axis]).isOk
#guard !(relation_declaration_edge contains_recursively
  { contains_recursively_parent with relation := counterfeit_instantiation }).isOk
#guard !(relation_declaration_edge contains_recursively
  { contains_recursively_parent with relation := { is_instantiation_of with endpoints := [] } }).isOk
#guard (declaration_validation.check { meta_axis with parent_relation := is_instance_of }).isSome
#guard (declaration_validation.check meta_axis).isNone

#guard (relation_declaration_edge contains_recursively contains_recursively_parent).isOk
#guard !(relation_declaration_edge contains_recursively
  { contains_recursively_parent with relation := is_contained_by }).isOk
#guard !(relation_declaration_edge contains_recursively
  { contains_recursively_parent with target := graph.name }).isOk
#guard !(relation_declaration_edge is_recursively_contained_by.source contains_recursively_parent).isOk

private def relation_reverses (originals : List Relation) (counterparts : List RelationCounterpart) :
    Except String (Std.HashMap String RelationCounterpart) := do
  let originals_by_id := Std.HashMap.ofList (originals.map fun original => (relation_model_id original, original))
  let mut names := Std.HashSet.ofList (originals.map (·.name))
  let mut reverses : Std.HashMap String RelationCounterpart := {}
  for counterpart in counterparts do
    if let some issue := counterpart_declaration_validation.check counterpart then
      throw s!"{counterpart.name}: {issue}"
    let some original := originals_by_id[counterpart.model_id]?
      | throw s!"{counterpart.name}: expected a declared original Relation"
    unless counterpart.original.endpoints == original.endpoints do
      throw s!"{counterpart.name}: endpoint pairs differ from {original.name}"
    if names.contains counterpart.name || reverses.contains counterpart.model_id then
      throw s!"{counterpart.name}: expected one distinct reverse name per Relation"
    names := names.insert counterpart.name
    reverses := reverses.insert counterpart.model_id { counterpart with original }
  return reverses

#guard (relation_reverses [contains_recursively] [is_recursively_contained_by]).isOk
#guard !(relation_reverses [is_contained_by] [is_recursively_contained_by]).isOk
#guard !(relation_reverses [is_contained_by]
  [{ contains with original := { is_contained_by with endpoints := is_child_of.endpoints } }]).isOk
#guard !(relation_reverses [contains_recursively, is_recursively_contained_by.source]
  [is_recursively_contained_by]).isOk

private def model_axis_values (axis_parents : List (String × AxisDeclaration)) (manifests : List Declaration)
    (nodes : List Node) (properties : List PropertyDeclaration)
    (relations : List Relation) : Std.HashMap String (List (String × String)) :=
  Std.HashMap.ofList (
    (manifests.map fun manifest =>
      (manifest.parent_fact.source, [("Authority", manifest.axes.authority),
        ("Ontology Level", manifest.axes.ontology_level)])) ++
    (nodes.map fun node => (node.ref.name, [("Authority", node.authority)])) ++
    (properties.map fun property =>
      (property_address property.ref, [("Authority", property.authority)])) ++
    (axis_parents.map fun (id, axis) =>
      (id, [("Authority", axis.axes.authority), ("Obligatoriness", axis.axes.obligatoriness)])) ++
    (relations.map fun relation => (relation_model_id relation, relation_axis_values relation)))

private def model_value_constraints (properties : List CompiledPropertyRule)
    (axis_parents : List (String × AxisDeclaration)) : Std.HashMap String Json :=
  Std.HashMap.ofList (
    (properties.map fun property => (property_address property.ref,
      value_constraints_json property.occurrences property.format property.values)) ++
    (axis_parents.map fun (id, axis) =>
      let codec : EntityValueCodec axis.value.format := string_value_codec
      (id, value_constraints_json axis.cardinality codec.name axis.value.cardinality)))

private def component_parameter_profiles (properties : List CompiledPropertyRule) : Json := Id.run do
  let candidates (ref : PropertyRef) :=
    (properties.find? (·.ref == ref)).toList.flatMap (·.witness_candidates .spec)
  let values (ref : PropertyRef) :=
    (candidates ref).filterMap (fun value => value.getStr?.toOption)
  let roles := none :: (values Component.Parameters.runtime_role.ref).map some
  let mut profiles := #[]
  for ordered in (candidates Component.Parameters.Order.ordered.ref).filterMap (·.getBool?.toOption) do
    for has_number in [false, true] do
      if !component_order_admitted ordered (if has_number then some 0 else none) then continue
      for execution in values Component.Parameters.execution.ref do
        for role in roles do
          let valid_role := @decide (component_runtime_role_constraint.holds (execution, role)) (by
            unfold component_runtime_role_constraint
            dsimp
            infer_instance)
          if valid_role then
            profiles := profiles.push (Json.mkObj [("ordered", toJson ordered), ("has_number", toJson has_number),
              ("execution", toJson execution), ("runtime_role", toJson role)])
  return .arr profiles

private def instantiation_bindings (nodes : List Node) (properties : List PropertyDeclaration)
    (placements : List ModelRelationFact) : Except String (List ModelRelationFact) := do
  let declarations :=
    (nodes.map fun node => (node.ref.name, node_parent.source)) ++
    (properties.map fun property => (property_address property.ref, property_parent.source))
  for (address, kind) in declarations do
    unless admits_instantiation kind kind do
      throw s!"{address}: no Model instantiation endpoint for {kind}"
  let bindings := (declarations.map fun (address, kind) =>
    (⟨address, is_instantiation_of, kind⟩ : ModelRelationFact)) ++ placements
  unless (bindings.map (·.source)).Nodup do throw "Duplicate Model instantiation source"
  return bindings

#guard !(instantiation_bindings [atom, atom] [] []).isOk
#guard
  match instantiation_bindings [atom] [Atom.header] [] with
  | .ok [node, property] =>
    node.source == atom.ref.name && node.target == node_parent.source &&
    property.source == property_address Atom.header.ref && property.target == property_parent.source
  | _ => false

/-- The canonical type index is a checked projection of the pinned ontology and Template catalog,
not a Project Architecture instance or an additional ontology declaration. -/
def canonical_model_schema (catalog : List Stage2.Template) (edges : List ModelTreeEdge) :
    Except String Json := do
  let require (id : String) (scope : TemplateScope) (sections : List String) : Except String Stage2.Template := do
    let [template] := catalog.filter (fun item => item.id == id && item.scope == scope)
      | throw s!"Canonical Model facet requires exactly one {id} Template"
    unless (template.sections :: template.section_alternatives).any (fun layout =>
        layout.filter sections.contains == sections) do
      throw s!"Canonical Model facet {id} is missing or reorders a required section"
    unless edges.any (fun edge => edge.child == template.address &&
        edge.parent == template.parent && edge.relation == template.parent_relation) do
      throw s!"Canonical Model facet {id} has no matching ontology placement"
    return template
  let reference (template : Stage2.Template) := Json.mkObj [
    ("id", toJson template.id), ("address", toJson template.address)]
  let ontology ← ["model_declaration", "node_declaration", "relation_declaration",
    "property_declaration", "axis_declaration", "derived_property_declaration",
    "derived_relation_declaration", "workflow_declaration", "lifecycle_declaration",
    "constraint_declaration", "validation_declaration"].mapM fun id => require id .model ["Formal Declaration"]
  let identities ← ["project_declaration", "component_declaration", "declared_package",
    "import_declaration"].mapM fun id => require id .project ["Formal Identity"]
  let sections := ["Formal Access", "Formal Contract", "Formal Solution"]
  let declarations ← ["declared_package", "import_declaration", "component_declaration"].mapM fun id =>
    require id .project sections
  let rules ← ["policy", "behavior_trait"].mapM fun id => require id .project ["Formal Claim"]
  return Json.mkObj [
    ("model", Json.mkObj [("ontology_definitions", toJson (ontology.map reference))]),
    ("structure_model", Json.mkObj [("identity_templates", toJson (identities.map reference))]),
    ("architecture_formal_spec_model", Json.mkObj [
      ("rule_templates", toJson (rules.map reference)),
      ("declaration_templates", toJson (declarations.map reference)), ("sections", toJson sections)])]

private def canonical_schema_test_edges : List ModelTreeEdge :=
  Stage2.template_catalog.map fun template =>
    ⟨template.address, template.name, template.parent, template.parent_relation⟩

#guard (canonical_model_schema Stage2.template_catalog canonical_schema_test_edges).isOk
#guard !(canonical_model_schema Stage2.template_catalog []).isOk
#guard !(canonical_model_schema
  (Stage2.template_catalog.map fun template =>
    if template.id == "declared_package" then { template with sections := ["Formal Identity"] }
    else template) canonical_schema_test_edges).isOk

private def binding_json (binding : ModelRelationFact) : Json :=
  Json.mkObj [("source", .str binding.source), ("relation", .str binding.relation.name),
    ("target", .str binding.target)]

def verify_model_tree (facts : List ModelRelationFact) (manifests : List Declaration)
    (nodes : List Node) (properties : List PropertyDeclaration) (compiled_properties : List CompiledPropertyRule)
    (axes : List AxisDeclaration)
    (relations : List (Relation × ModelRelationFact)) (counterparts : List RelationCounterpart)
    (compatibility_templates : List AtomTemplate) (constraint_bindings : List ModelRelationFact)
    (additions : List AtomTemplate := []) : IO Unit := do
  let parent_facts := facts ++ manifests.map Declaration.parent_fact
  for fact in parent_facts do
    unless [is_contained_by, is_child_of, is_narrower_than, is_instantiation_of].any
        (·.same_ssot_definition fact.relation) do
      throw (IO.userError s!"{fact.source}: expected a canonical Model parent Relation")
  IO.ofExcept (verify_axis_membership parent_facts axes)
  let catalog := Stage2.template_catalog ++ additions.map Stage2.project_template_view
  let direct_edges ← IO.ofExcept (template_edges parent_facts catalog compatibility_templates axes)
  let relation_edges ← IO.ofExcept (relations.mapM (fun (relation, fact) => relation_declaration_edge relation fact))
  let instantiations ← IO.ofExcept (instantiation_bindings nodes properties
    (parent_facts.filter (·.relation.name == is_instantiation_of.name) ++ relations.map Prod.snd))
  let originals := relations.map Prod.fst
  for relation in originals do
    IO.ofExcept (validate_relation_in_model axes relation)
  let pairing ← IO.ofExcept (relation_reverses originals counterparts)
  let property_edges ← IO.ofExcept (ordered_property_edges nodes properties)
  for declaration in manifests do
    if let some issue := declaration_validation.check declaration then
      throw (IO.userError s!"{declaration.name}: {issue}")
  for node in nodes do
    unless direct_edges.any (fun edge => edge.child == node.ref.name) do
      throw (IO.userError s!"Node has no declared Model parent: {node.ref.name}")
  let edges := direct_edges ++ property_edges ++ relation_edges
  let axis_parents := parent_facts.filterMap fun fact =>
    (axis_at_parent axes fact).map (fun axis => (fact.source, axis))
  let axis_values := model_axis_values axis_parents manifests nodes properties originals
  let value_constraints := model_value_constraints compiled_properties axis_parents
  let templates := Std.HashMap.ofList (catalog.map (fun template => (template.address, template)))
  let roots := model_roots.map fun root => (⟨root.kind, root.model.name⟩ : Stage2.RootDeclaration)
  IO.ofExcept (Stage2.validate_roots anechoic_project.project_name anechoic_project.project_model.isSome roots)
  let endpoints ← IO.ofExcept (relation_endpoint_fields direct_edges templates axes originals pairing)
  let tree ← IO.ofExcept (model_tree model_roots edges axis_values pairing templates
    (parent_notations originals pairing) value_constraints endpoints)
  let schema ← IO.ofExcept (canonical_model_schema catalog edges)
  let atom_schemas ← verify_atom_schemas direct_edges nodes properties
  let constraint_keys := constraint_bindings.map fun binding => (binding.source, binding.target)
  unless constraint_keys.Nodup do
    throw (IO.userError "Repeated Population Constraint binding")
  for binding in constraint_bindings do
    unless nodes.any (fun node => node.ref.name == binding.target) do
      throw (IO.userError s!"{binding.source}: unknown Constraint subject {binding.target}")
  if let some path ← IO.getEnv "ANECHOIC_MODEL_TREE_OUTPUT" then
    let annotated := tree
      |>.setObjVal! "canonical_model_schema" schema
      |>.setObjVal! "constraint_bindings" (toJson (constraint_bindings.map binding_json))
      |>.setObjVal! "instantiation_bindings" (toJson (instantiations.map binding_json))
      |>.setObjVal! "component_parameter_profiles" (component_parameter_profiles compiled_properties)
      |>.setObjVal! "templates" (toJson (catalog.map fun template =>
        Json.mkObj ([("id", toJson template.id), ("address", toJson template.address),
          ("scope", toJson (match template.scope with
            | .model => "model" | .project => "project" | .ticket => "ticket"
            | .project_config => "project_config")),
          ("sections", toJson template.sections),
          ("formal_language", toJson template.formal_language.fence_tag)] ++
          (if template.formal_section_languages.isEmpty then [] else
            [("formal_section_languages", Json.mkObj
              (template.formal_section_languages.map fun (name, language) => (name, toJson language.fence_tag)))]) ++
          (if template.section_alternatives.isEmpty then [] else
            [("section_alternatives", toJson template.section_alternatives)]))))
    IO.FS.writeFile path (annotated.pretty ++ "\n")
  IO.println s!"PASS Stage 2 Model tree and {atom_schemas} inherited Atom schema checks"

end Anechoic.Model
