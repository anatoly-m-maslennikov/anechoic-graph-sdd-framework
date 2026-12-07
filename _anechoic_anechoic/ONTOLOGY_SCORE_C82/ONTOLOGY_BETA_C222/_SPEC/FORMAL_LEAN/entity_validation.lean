import model_manifests

namespace Anechoic.Model

open Lean Anechoic.RelationModel

structure EntityValueCodec (Format : Type) where
  name : Name
  decode : Json → Except String Format
  equality : DecidableEq Format

def string_value_codec : EntityValueCodec String := ⟨``String, Json.getStr?, inferInstance⟩
def nat_value_codec : EntityValueCodec Nat := ⟨``Nat, Json.getNat?, inferInstance⟩
def empty_value_codec : EntityValueCodec Empty :=
  ⟨``Empty, fun _ => .error "Property holds no direct values", inferInstance⟩

def atom_family_value_codec : EntityValueCodec AtomFamily where
  name := ``AtomFamily
  equality := inferInstance
  decode := fun value => do
    let marker ← value.getStr?
    let some family := [AtomFamily.spec, .ticket, .project_config].find? (·.marker == marker)
      | throw "Unknown Atom family"
    return family

def atom_container_value_codec : EntityValueCodec AtomContainerRef where
  name := ``AtomContainerRef
  equality := inferInstance
  decode := fun value => do
    match (← value.getArr?).toList with
    | [.str "component", .str id] => return .component id
    | [.str "atom", .str id] => return .atom id
    | _ => throw "Expected a Component or Atom reference"

structure CompiledPropertyRule where
  ref : PropertyRef
  owner : PropertySubject
  occurrences : Cardinality
  values : Cardinality
  format : Name
  accepts : AtomFamily → List String → Json → Except String Unit

def compile_property_rule (property : PropertyManifest) (codec : EntityValueCodec property.value.format)
    (extensions : AtomFamily → List String → List property.value.format := fun _ _ => []) :
    CompiledPropertyRule where
  ref := property.ref
  owner := property.subject
  occurrences := property.cardinality
  values := property.value.cardinality
  format := codec.name
  accepts := fun family custom value => do
    let decoded ← codec.decode value
    let allowed :=
      match property.value.rule with
      | none => true
      | some .open_list => (extensions family custom).any (fun entry => @decide _ (codec.equality decoded entry))
      | some (.closed_list values) => values.any (fun entry => @decide _ (codec.equality decoded entry))
      | some (.predicate _ decision) => @decide _ (decision decoded)
    unless allowed do throw "Value violates its Property rule"

structure EntityTemplate where
  name : String
  applies_to : NodeRef
  properties : List CompiledPropertyRule := []

structure ModelEntity where
  kind : NodeRef
  parents : List ModelRelationFact
  properties : List CompiledPropertyRule
  template : Option EntityTemplate := none
  custom_ticket_statuses : List String := []

structure EffectiveProperty where
  path : List String
  rules : List CompiledPropertyRule

structure CompiledEntity where
  kind : NodeRef
  family : AtomFamily
  template : Option String
  properties : List EffectiveProperty
  custom_ticket_statuses : List String

private def atom_kind_lineage (facts : List ModelRelationFact) (kind : NodeRef) :
    Except String (List String) := do
  let mut current := kind.name
  let mut lineage := []
  for _ in [:facts.length + 1] do
    if lineage.contains current then throw s!"Cyclic Atom ancestry at {current}"
    lineage := current :: lineage
    if current == atom.ref.name then return lineage
    let parents := facts.filter fun fact =>
      fact.source == current && fact.relation.name == is_narrower_than.name
    match parents with
    | [fact] => current := fact.target
    | _ => throw s!"Expected exactly one narrowing parent for {current}"
  throw s!"Unresolved Atom ancestry for {kind.name}"

private def relation_property_admitted (lineage : List String) (property : CompiledPropertyRule) : Bool :=
  if property.ref.path.dropLast == Atom.Header.relations.ref.path then
    relation_catalog.any fun relation =>
      relation.name == property.ref.path.getLastD "" && relation.endpoints.any fun pair =>
        pair.source.level != .model_entities &&
          (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any lineage.contains ||
            pair.source.allowed_types.contains atom_relation_source_path)
  else true

private def intersect_cardinality (left right : Cardinality) : Cardinality :=
  ⟨max left.minimum right.minimum, match left.maximum, right.maximum with
    | none, maximum | maximum, none => maximum
    | some left, some right => some (min left right)⟩

private def model_path (path : List String) : String := String.intercalate "." path

private def merge_properties (entries : List CompiledPropertyRule) : Except String (List EffectiveProperty) := do
  let mut effective : List EffectiveProperty := []
  for entry in entries do
    let path := entry.ref.path
    let parent := path.dropLast
    unless !path.isEmpty && (property_cardinality_validation.check entry.occurrences).isNone &&
        (property_cardinality_validation.check entry.values).isNone do
      throw s!"{model_path path}: invalid compiled Property declaration"
    let expected_owner := if parent.isEmpty then
      entry.ref.node.map (fun node => PropertySubject.owned (.node node))
    else some (.owned (.property ⟨entry.ref.node, parent⟩))
    unless some entry.owner == expected_owner &&
        (parent.isEmpty || entries.any (·.ref.path == parent)) do
      throw s!"{model_path path}: unknown Property owner"
    if let some previous := effective.find? (·.path == path) then
      let bounds := previous.rules.foldl (fun bounds rule =>
        (intersect_cardinality bounds.1 rule.occurrences, intersect_cardinality bounds.2 rule.values))
        (entry.occurrences, entry.values)
      unless previous.rules.all (·.format == entry.format) &&
          (property_cardinality_validation.check bounds.1).isNone &&
          (property_cardinality_validation.check bounds.2).isNone do
        throw s!"{model_path path}: conflicting inherited Property rules"
      effective := effective.map fun property =>
        if property.path == path then { property with rules := property.rules ++ [entry] } else property
    else
      effective := effective ++ [⟨path, [entry]⟩]
  return effective

private def atom_family_bindings := [spec_atom_family, ticket_atom_family, project_config_atom_family]

def validate_model_entity (entity : ModelEntity) : Except String CompiledEntity := do
  let lineage ← atom_kind_lineage entity.parents entity.kind
  let some (_, family) := atom_family_bindings.find? (fun (ref, _) => lineage.contains ref.name)
    | throw s!"{entity.kind.name}: expected a concrete Atom family"
  unless decide (entity.properties.map (·.ref)).Nodup do
    throw "Duplicate Model Property declaration"
  let inherited := entity.properties.filter fun property =>
    property.ref.node.any (fun node => lineage.contains node.name) &&
      relation_property_admitted lineage property
  let additions ← match entity.template with
    | none => pure []
    | some template =>
      if lineage.contains template.applies_to.name && decide (template.properties.map (·.ref)).Nodup &&
          template.properties.all (fun property =>
          property.ref.node == some template.applies_to && relation_property_admitted lineage property) then
        pure template.properties
      else throw s!"Template {template.name} does not apply to {entity.kind.name}"
  let properties ← merge_properties (inherited ++ additions)
  let roots := (properties.filter (fun property => property.path.length == 1)).map fun property =>
    let bounds := property.rules.foldl (fun bounds rule =>
      (intersect_cardinality bounds.1 rule.occurrences, intersect_cardinality bounds.2 rule.values))
      (⟨0, none⟩, ⟨0, none⟩)
    { label := property.path.getLastD "", occurrences := bounds.1, values := bounds.2 : AtomRootProperty }
  if let some issue := atom_validation.check (roots.map (·.label), roots) then
    throw issue
  let referenced := atom_identity :: ((atom_status_constraint []).properties ++
    atom_template_constraint.properties).map PropertyManifest.ref
  for reference in referenced do
    unless properties.any (·.path == reference.path) do
      throw s!"{model_path reference.path}: missing Property required by the Atom Model"
  return ⟨entity.kind, family, entity.template.map (·.name), properties, entity.custom_ticket_statuses⟩

private structure PropertyOccurrence where
  label : String
  values : Array Json
  children : Json

private def decode_occurrence (value : Json) : Except String PropertyOccurrence :=
  match value with
  | .arr #[.str label, .arr values, .arr children] => .ok ⟨label, values, .arr children⟩
  | _ => .error "Expected [Property label, values array, children array]"

private def validate_occurrences (entity : CompiledEntity) :
    Nat → List String → Json → Except String Unit
  | 0, path, _ => .error s!"{model_path path}: exceeds compiled Property depth"
  | fuel + 1, path, input => do
    let occurrences ← (← input.getArr?).mapM decode_occurrence
    let children := entity.properties.filter fun property => property.path.dropLast == path
    for occurrence in occurrences do
      unless children.any (fun property => property.path.getLastD "" == occurrence.label) do
        throw s!"{model_path (path ++ [occurrence.label])}: unknown Property"
    for child in children do
      let child_path := model_path child.path
      let matching := occurrences.filter fun occurrence => occurrence.label == child.path.getLastD ""
      for rule in child.rules do
        unless cardinality_allows rule.occurrences matching.size do
          throw s!"{child_path}: invalid Property occurrence count"
        for occurrence in matching do
          unless cardinality_allows rule.values occurrence.values.size do
            throw s!"{child_path}: invalid value count"
          for value in occurrence.values do
            (rule.accepts entity.family entity.custom_ticket_statuses value).mapError (fun issue =>
              s!"{child_path}: {issue}")
      for occurrence in matching do
        validate_occurrences entity fuel child.path occurrence.children

private def instance_values (input : Json) : List String → Except String (Option (Array Json))
  | [] => .ok none
  | label :: rest => do
    let occurrences ← (← input.getArr?).mapM decode_occurrence
    match occurrences.find? (·.label == label) with
    | none => return none
    | some occurrence =>
      if rest.isEmpty then return some occurrence.values
      else instance_values occurrence.children rest

def validate_entity_instance (entity : CompiledEntity) (input : Json) : Except String Unit := do
  validate_occurrences entity (entity.properties.length + 1) [] input
  let family ← instance_values input Atom.Header.family.ref.path
  unless family == some #[.str entity.family.marker] do
    throw "Header.Atom Family: does not match the compiled entity"
  match ← instance_values input Atom.Header.State.status.ref.path with
  | some #[.str status] =>
    let admission : Decidable
        ((atom_status_constraint entity.custom_ticket_statuses).holds (entity.family, status)) :=
      inferInstanceAs (Decidable (status ∈ allowed_atom_statuses entity.family entity.custom_ticket_statuses))
    unless @decide _ admission do
      throw s!"Header.State.Status: {(atom_status_constraint entity.custom_ticket_statuses).name}"
  | _ => throw "Header.State.Status: expected one Status"
  let template ← instance_values input Atom.Header.Context.template.ref.path
  unless template == entity.template.map (fun name => #[.str name]) do
    throw "Header.Context.Template: does not match the compiled entity"
  let admission : Decidable (atom_template_constraint.holds (entity.family, entity.template)) :=
    inferInstanceAs (Decidable (entity.family = .ticket → entity.template.isSome = true))
  unless @decide _ admission do
    throw s!"Header.Context.Template: {atom_template_constraint.name}"

def verify_compiled_entities (parents : List ModelRelationFact)
    (properties : List CompiledPropertyRule) : IO Unit := do
  let candidates := parents.filterMap fun parent =>
    if parent.relation.name == is_narrower_than.name then some ⟨parent.source⟩ else none
  let mut count := 0
  for kind in candidates do
    if let .ok lineage := atom_kind_lineage parents kind then
      if atom_family_bindings.any (fun (ref, _) => lineage.contains ref.name) then
        match validate_model_entity { kind, parents, properties } with
        | .ok _ => count := count + 1
        | .error issue => throw (IO.userError s!"{kind.name}: {issue}")
  IO.println s!"PASS {count} compiled Atom entity schemas"

end Anechoic.Model
