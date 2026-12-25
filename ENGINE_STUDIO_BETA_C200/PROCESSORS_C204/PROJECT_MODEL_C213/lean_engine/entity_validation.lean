import parent_relation_admission
import stage2_model

namespace Anechoic.Model

open Lean Anechoic.RelationModel

structure EntityValueCodec (Format : Type) where
  name : Name
  decode : Json → Except String Format
  encode : Format → Json
  equality : DecidableEq Format

def string_value_codec : EntityValueCodec String := ⟨``String, Json.getStr?, Json.str, inferInstance⟩
def nat_value_codec : EntityValueCodec Nat := ⟨``Nat, Json.getNat?, toJson, inferInstance⟩
def int_value_codec : EntityValueCodec Int := ⟨``Int, Json.getInt?, toJson, inferInstance⟩
def bool_value_codec : EntityValueCodec Bool := ⟨``Bool, Json.getBool?, Json.bool, inferInstance⟩

def empty_value_codec : EntityValueCodec Empty :=
  ⟨``Empty, fun _ => .error "Property holds no direct values", Empty.elim, inferInstance⟩

def atom_family_value_codec : EntityValueCodec AtomFamily where
  name := ``AtomFamily
  encode := fun family => .str family.marker
  equality := inferInstance
  decode := fun value => do
    let marker ← value.getStr?
    let some family := [AtomFamily.spec, .ticket, .project_config].find? (·.marker == marker)
      | throw "Unknown Atom family"
    return family

structure CompiledPropertyRule where
  ref : PropertyRef
  owner : PropertySubject
  occurrences : Cardinality
  values : Cardinality
  format : Name
  authority : String
  declaration_issue : Option String
  has_value_rule : Bool
  accepts : AtomFamily → Json → Except String Unit
  witness_candidates : AtomFamily → List Json

def compile_property_rule (property : PropertyDeclaration) (codec : EntityValueCodec property.value.format)
    (extensions : AtomFamily → List property.value.format := fun _ => []) :
    CompiledPropertyRule where
  ref := property.ref
  owner := property.subject
  occurrences := property.cardinality
  values := property.value.cardinality
  format := codec.name
  authority := property.authority
  declaration_issue := property_declaration_validation.check property
  has_value_rule := property.value.rule.isSome
  witness_candidates := fun family =>
    match property.value.rule with
    | some .open_list => (extensions family).map codec.encode
    | some (.closed_list values) => values.map codec.encode
    | some (.predicate _ _ witness) => witness.toList.map codec.encode
    | none => []
  accepts := fun family value => do
    let decoded ← codec.decode value
    let allowed :=
      match property.value.rule with
      | none => true
      | some .open_list => (extensions family).any (fun entry => @decide _ (codec.equality decoded entry))
      | some (.closed_list values) => values.any (fun entry => @decide _ (codec.equality decoded entry))
      | some (.predicate _ decision _) => @decide _ (decision decoded)
    unless allowed do throw "Value violates its Property rule"

structure EntityTemplate where
  name : String
  applies_to : NodeRef
  properties : List CompiledPropertyRule := []

structure EntityInstanceRule where
  scope : NodeRef
  name : String
  properties : List PropertyRef
  check : Json → Except String Unit

def compile_instance_rule (scope : NodeRef) (constraint : InstanceConstraint α)
    (decode : Json → Except String α) (decision : DecidablePred constraint.holds) : EntityInstanceRule where
  scope := scope
  name := constraint.name
  properties := constraint.properties.map PropertyDeclaration.ref
  check := fun input => do
    let instance_value ← decode input
    unless @decide _ (decision instance_value) do throw constraint.name

structure ModelEntity where
  kind : NodeRef
  parents : List ModelRelationFact
  properties : List CompiledPropertyRule
  template : Option EntityTemplate := none
  model_config_templates : List AtomTemplate := []
  value_witnesses : List (List String × Json) := []
  instance_rules : List EntityInstanceRule := []
  instance_witness : Option Json := none

structure EffectiveProperty where
  path : List String
  rules : List CompiledPropertyRule

structure CompiledEntity where
  kind : NodeRef
  family : AtomFamily
  is_asset : Bool
  template : Option AtomTemplate
  properties : List EffectiveProperty
  instance_rules : List EntityInstanceRule
  projected_relations : List String

def model_parent_label (address relation : String) : String :=
  let separator := if relation == is_instantiation_of.name then "///"
    else if relation == is_instance_of.name then "$"
    else if relation == is_child_of.name && address.contains model_parentage_separator then model_parentage_separator else "/"
  (address.splitOn separator).getLastD address

def record_model_chain_name (owners : Std.HashMap String String) (label address : String) :
    Except String (Std.HashMap String String) := do
  if let some other := owners[label]? then
    throw s!"Repeated Model name '{label}' on one parent chain at {other} and {address}"
  return owners.insert label address

private def atom_kind_lineage (facts : List ModelRelationFact) (kind : NodeRef) :
    Except String (List String) := do
  let namespace_parents := [atom_parent, node_parent, graph_parent]
  let mut current := kind.name
  let mut lineage := []
  let mut names : Std.HashMap String String := {}
  let mut reached_atom := false
  for _ in [:facts.length + namespace_parents.length + 1] do
    -- Only narrowing through Atom contributes inherited Properties and Templates.
    if !reached_atom then
      if lineage.contains current then throw s!"Cyclic Atom ancestry at {current}"
      lineage := current :: lineage
      reached_atom := current == atom.ref.name
    let parents := facts.filter fun fact => fact.source == current &&
      (fact.relation.name == is_narrower_than.name ||
        (reached_atom && [is_contained_by.name, is_child_of.name, is_instance_of.name].contains fact.relation.name))
    if reached_atom && current == anechoic_model.address then
      unless parents.isEmpty do throw s!"The Model root {current} cannot have a parent"
      let _ ← record_model_chain_name names anechoic_model.name current
      return lineage
    let declared := if reached_atom then namespace_parents.find? (·.source == current) else none
    let parent ← match parents, declared with
      | [fact], _ => pure fact
      | [], some governing => pure governing
      | _, _ => if reached_atom then throw s!"Expected exactly one Model parent for {current}"
                else throw s!"Expected exactly one narrowing parent for {current}"
    let allowed := if reached_atom then [is_narrower_than, is_contained_by, is_child_of]
      else [is_narrower_than]
    unless allowed.any (·.same_ssot_definition parent.relation) do
      throw s!"{current}: expected a canonical Model ancestry Relation"
    if declared.any (fun governing => parent.target != governing.target ||
        parent.relation.name != governing.relation.name) then
      throw s!"{current} does not have its declared Model parent"
    let label := model_parent_label current parent.relation.name
    if label.trimAscii.isEmpty then throw s!"Empty Model name at {current}"
    names ← record_model_chain_name names label current
    current := parent.target
  throw s!"Unresolved Atom ancestry for {kind.name}"

private def intersect_cardinality (left right : Cardinality) : Cardinality :=
  ⟨max left.minimum right.minimum, match left.maximum, right.maximum with
    | none, maximum | maximum, none => maximum
    | some left, some right => some (min left right)⟩

def atom_role (family : AtomFamily) (kind : NodeRef) : String :=
  match family with
  | .spec => specification_atom_role
  | .project_config => default_project_config_role
  | .ticket => (ticket_role_at kind.name).getD "Task"

private def admitted_atom_roles (family : AtomFamily) (kind : NodeRef) : List String :=
  if family == .project_config then project_config_atom_roles else [atom_role family kind]

private def atom_role_nodes : List AtomFamilyBinding := [
  spec_atom_family,
  project_config_atom_family,
  { node_ref := task_template.ref, family := .ticket },
  { node_ref := ⟨ticket_issue_parent.source⟩, family := .ticket },
  { node_ref := ⟨ticket_asset_parent.source⟩, family := .ticket }
]

private def base_atom_id (reference : String) : Bool :=
  ((compile_property_rule Atom.Header.Identity.id string_value_codec).accepts .spec (.str reference)).isOk

private def exact_atom_revision (reference : String) : Bool :=
  match reference.splitOn "@" with
  | [id, revision] =>
    match revision.splitOn "-" with
    | [number] | [number, "draft"] =>
      base_atom_id id && !number.isEmpty && number.toList.head? != some '0' &&
        number.toList.all Char.isDigit
    | _ => false
  | _ => false

private def accepts_atom_role (target : Endpoint) (reference : String) : Bool :=
  let stable_id := (reference.splitOn "@").headD ""
  ((stable_id.splitOn "-")[1]?).any fun code =>
    atom_role_nodes.any fun binding =>
      let kind := binding.node_ref
      (admitted_atom_roles binding.family kind).any (fun role => code == role_midfix role) &&
        (target.allowed_types.isEmpty || target.allowed_types.any fun allowed =>
          atom_relation_endpoint_type allowed &&
            (allowed == atom.ref.name || allowed == atom_relation_source_path ||
              allowed == kind.name || allowed.startsWith (kind.name ++ "//") ||
              kind.name.startsWith (allowed ++ "//")))

private def accepts_target_reference (target : Endpoint) (reference : String) : Bool :=
  !reference.trimAscii.isEmpty && reference.trimAscii.toString == reference &&
    match target.reference_form with
    | some "base_atom_id" => base_atom_id reference && accepts_atom_role target reference
    | some "exact_atom_revision" => exact_atom_revision reference && accepts_atom_role target reference
    | _ =>
      if target.level == .instances && !target.allowed_types.isEmpty &&
          target.allowed_types.all atom_relation_endpoint_type then
        (base_atom_id reference || exact_atom_revision reference) && accepts_atom_role target reference
      else true

private def compile_relation_reference (lineage : List String) (relation : Relation)
    (targets : List Endpoint) : CompiledPropertyRule :=
  let values := relation.endpoint_constraints.foldl (fun bounds rule =>
    if rule.side == .source && rule.applies_to.all (fun scope =>
        lineage.contains scope || scope == atom_relation_source_path) then
      rule.other_count.elim bounds (intersect_cardinality bounds)
    else bounds) ⟨1, none⟩
  let property := atom_relation_property relation values
  let codec : EntityValueCodec String := { string_value_codec with decode := fun value => do
    let reference ← value.getStr?
    unless targets.any (fun target => accepts_target_reference target reference) do
      throw "Expected a reference admitted by the Relation target"
    return reference }
  compile_property_rule property codec

private def applicable_atom_relations (lineage : List String) : List (Relation × List Endpoint) :=
  relation_catalog.filterMap fun relation =>
    let targets := relation.endpoints.filterMap fun pair =>
      if pair.source.level != .model_entities &&
          (pair.source.allowed_types.isEmpty || pair.source.allowed_types.any lineage.contains ||
            pair.source.allowed_types.contains atom_relation_source_path) then some pair.target
      else none
    if !targets.isEmpty && Atom.Header.relations.child_names == some .relation_catalog &&
        atom_relation_names.contains relation.name then
      some (relation, targets)
    else none

private def model_path (path : List String) : String := String.intercalate "." path

private def in_inherited_scope (lineage : List String) (scope : NodeRef) (reference : NodeRef) : Bool :=
  reference == scope || (lineage.takeWhile (· != scope.name)).contains reference.name

private def merge_properties (lineage : List String) (entries : List CompiledPropertyRule) :
    Except String (List EffectiveProperty) := do
  unless decide (entries.map (·.ref)).Nodup do
    throw "Duplicate Model Property declaration across the Model and Template"
  let mut effective : List EffectiveProperty := []
  for entry in entries do
    let path := entry.ref.path
    let parent := path.dropLast
    if let some issue := entry.declaration_issue then
      throw s!"{model_path path}: {issue}"
    unless authority_values.contains entry.authority do
      throw s!"{model_path path}: Property Authority must be SSOT or Derived"
    unless (named_property_validation entry.owner (path.getLastD "") entry.occurrences).isNone &&
        (property_cardinality_validation.check entry.values).isNone do
      throw s!"{model_path path}: invalid compiled Property declaration"
    let expected_owner := if parent.isEmpty then
      entry.ref.node.map (fun node => PropertySubject.owned (.node node))
    else some (.owned (.property ⟨entry.ref.node, parent⟩))
    let has_parent := entries.any fun candidate =>
      candidate.ref.path == parent && entry.ref.node.any (fun scope =>
        candidate.ref.node.any (in_inherited_scope lineage scope))
    unless some entry.owner == expected_owner && (parent.isEmpty || has_parent) do
      throw s!"{model_path path}: unknown Property owner"
    if let some previous := effective.find? (·.path == path) then
      let bounds := previous.rules.foldl (fun bounds rule =>
        (intersect_cardinality bounds.1 rule.occurrences, intersect_cardinality bounds.2 rule.values))
        (entry.occurrences, entry.values)
      unless previous.rules.all (·.format == entry.format) &&
          (property_cardinality_validation.check bounds.1).isNone &&
          (property_cardinality_validation.check bounds.2).isNone do
        throw s!"{model_path path}: conflicting inherited Property rules"
      let authorities := (entry :: previous.rules).map (·.authority)
      unless authorities.eraseDups.length ≤ 1 do
        throw s!"{model_path path}: conflicting inherited Property Authority"
      effective := effective.map fun property =>
        if property.path == path then { property with rules := property.rules ++ [entry] } else property
    else
      effective := effective ++ [⟨path, [entry]⟩]
  return effective

private def validate_inherited_values (entity : ModelEntity) (family : AtomFamily)
    (properties : List EffectiveProperty) (property : EffectiveProperty) : Except String Unit := do
  let restricted := property.rules.filter (·.has_value_rule)
  let expects_value := property.rules.any (fun rule => rule.values.minimum > 0) &&
    property.rules.all (fun rule => rule.occurrences.maximum != some 0)
  let required := property.rules.any (fun rule => rule.occurrences.minimum > 0)
  if expects_value && property.rules.any (·.format == empty_value_codec.name) then
    let unavoidable := properties.all fun ancestor =>
      !ancestor.path.isPrefixOf property.path ||
        (ancestor.rules.any (fun rule => rule.occurrences.minimum > 0) &&
          !ancestor.rules.any (·.authority == "Derived"))
    if unavoidable then throw s!"{model_path property.path}: a required authored Property cannot hold an Empty value"
  if expects_value && !restricted.isEmpty && (required || restricted.length > 1) then
    let supplied := entity.value_witnesses.filterMap fun (path, value) =>
      if path == property.path then some value else none
    let candidates := supplied ++ restricted.flatMap (fun rule => rule.witness_candidates family)
    unless candidates.any (fun value =>
        property.rules.all (fun rule => (rule.accepts family value).isOk)) do
      throw s!"{model_path property.path}: inherited value rules have no verified common value"

private def atom_family_bindings := [spec_atom_family, ticket_atom_family, project_config_atom_family]

private def resolve_atom_template (family : AtomFamily) (entity : ModelEntity) (lineage : List String) :
    Except String (Option AtomTemplate × NodeRef × List String) := do
  let templates := atom_templates family entity.model_config_templates
  let nearest := lineage.reverse.findSome? fun kind =>
    templates.find? (fun template => template.ref.name == kind)
  let selected ← match entity.template with
    | some request =>
      match templates.find? (·.accepts request.name) with
      | some template => pure (some template)
      | none => throw s!"Header.Directive.Template: unknown {family.marker} Template {request.name}"
    | none => pure (nearest.or (default_atom_template family entity.model_config_templates))
  let some selected := selected
    | if entity.kind == project_config_atom_family.node_ref then return (none, entity.kind, lineage)
      else throw s!"Header.Directive.Template: {entity.kind.name} requires a concrete Template"
  if nearest.any (fun template => template.ref == selected.ref) then
    return (some selected, entity.kind, lineage)
  let selected_lineage ← atom_kind_lineage entity.parents selected.ref
  unless selected_lineage.contains entity.kind.name do
    throw s!"Header.Directive.Template: {selected.token} does not apply to {entity.kind.name}"
  return (some selected, selected.ref, selected_lineage)

def validate_model_template_catalog (parents : List ModelRelationFact)
    (templates : List AtomTemplate) : Except String Unit := do
  for binding in atom_family_bindings do
    unless atom_template_catalog_valid binding.family templates do
      throw s!"Header.Directive.Template: invalid Model catalog for {binding.family.marker}"
  for template in templates do
    let lineage ← (atom_kind_lineage parents template.ref).mapError (fun issue =>
      s!"Header.Directive.Template: {issue}")
    let families := atom_family_bindings.filter (fun binding => lineage.contains binding.node_ref.name)
    unless families.any (fun binding => binding.family.template_scope == template.scope) &&
        families.length == 1 && lineage.reverse[1]? == some template.parent.name do
      throw s!"Header.Directive.Template: {template.token} is outside its declared Atom family ancestry"
    if template.scope == .ticket && (ticket_role template).isNone then
      throw s!"Header.Directive.Template: {template.token} requires Task, Issue, or Asset ancestry"

def project_template_parents (parents : List ModelRelationFact) (templates : List AtomTemplate) :
    Except String (List ModelRelationFact) := do
  for template in templates do
    if parents.any (·.source == template.ref.name) then
      throw s!"Header.Directive.Template: {template.token} already has a Model identity"
    if !(decide template.sections.Nodup) || template.sections.any (fun name =>
        name == Atom.Content.summary.property.name || name.trimAscii.isEmpty ||
          name != name.trimAscii.toString || name.contains '\n') then
      throw s!"Header.Directive.Template: {template.token} has invalid body sections"
  return parents ++ templates.map (fun template => ⟨template.ref.name, is_narrower_than, template.parent.name⟩)

def validate_project_template_additions (parents : List ModelRelationFact)
    (canonical_templates additions : List AtomTemplate) : Except String (List ModelRelationFact) := do
  let combined ← project_template_parents parents additions
  let effective := canonical_templates ++ additions
  validate_model_template_catalog combined effective
  let canonical_headings := Stage2.template_catalog.flatMap Stage2.Template.all_sections
  Stage2.validate_projected_headings ([Atom.Content.summary.property.name] ++ canonical_headings ++
    effective.flatMap (fun template => (Stage2.project_template_view template).all_sections))
  return combined

def check_compiled_project_templates (modules : List Name)
    (parents canonical_templates : Name) : Elab.Command.CommandElabM Unit := do
  let env ← getEnv
  let mut templates : Array (TSyntax `term) := #[]
  for module_name in modules do
    let some index := env.getModuleIdx? module_name
      | throwError "Missing Project Config module {module_name}"
    let definitions := env.header.moduleData[index]!.constants.filter fun declaration =>
      declaration.type.isConstOf ``AtomTemplate
    let #[definition] := definitions
      | throwError "{module_name}: expected one compiled AtomTemplate"
    templates := templates.push ⟨(mkIdent definition.name).raw⟩
  Elab.Command.elabCommand (← `(#eval (show IO Unit from do
    let _ ← IO.ofExcept (validate_project_template_additions
      $(mkIdent parents) $(mkIdent canonical_templates) [$templates,*])
    pure ())))

private def compile_inherited_instance_rules (lineage : List String)
    (properties : List CompiledPropertyRule) (rules : List EntityInstanceRule) :
    Except String (List EntityInstanceRule) := do
  let applied := rules.filter (fun rule => lineage.contains rule.scope.name)
  unless decide (applied.map (fun rule => (rule.scope, rule.name))).Nodup do
    throw "Duplicate Instance Constraint in the same Model scope"
  for rule in applied do
    unless !rule.name.trimAscii.isEmpty && 2 ≤ rule.properties.length && decide rule.properties.Nodup do
      throw s!"{rule.name}: invalid Instance Constraint declaration"
    for reference in rule.properties do
      unless reference.node.any (in_inherited_scope lineage rule.scope) &&
          properties.any (·.ref == reference) do
        throw s!"{rule.name}: no Property in its Model scope at {model_path reference.path}"
  return applied

private def atom_instance_constraint_properties : List PropertyRef :=
  (atom_status_constraint.properties ++ atom_summary_status_constraint.properties ++ atom_template_constraint.properties ++
    ticket_navigation_label_constraint.properties ++ atom_parent_relations_constraint.properties ++
    component_declaration_container_constraint.properties ++
    spec_header_metadata_constraint.properties ++ atom_context_role_constraint.properties ++
    ticket_target_constraint.properties).map
    PropertyDeclaration.ref

private def compile_model_entity (entity : ModelEntity) : Except String CompiledEntity := do
  let lineage ← atom_kind_lineage entity.parents entity.kind
  let [binding] := atom_family_bindings.filter (fun binding => lineage.contains binding.node_ref.name)
    | throw s!"{entity.kind.name}: expected exactly one Atom family in its Model ancestry"
  let family := binding.family
  validate_model_template_catalog entity.parents entity.model_config_templates
  let (template, kind, lineage) ← resolve_atom_template family entity lineage
  let templates := spec_templates ++ ticket_templates ++ entity.model_config_templates
  for (parent, child) in lineage.zip lineage.tail do
    if let some declared := templates.find? (fun candidate => candidate.ref.name == child) then
      unless declared.parent.name == parent do
        throw s!"Header.Directive.Template: {declared.token} does not have its declared Model parent"
  unless decide (entity.properties.map (·.ref)).Nodup do
    throw "Duplicate Model Property declaration"
  let inherited := entity.properties.filter fun property =>
    property.ref.node.any (fun node => lineage.contains node.name)
  let additions ← match entity.template with
    | none => pure []
    | some template =>
      if lineage.contains template.applies_to.name && decide (template.properties.map (·.ref)).Nodup &&
          template.properties.all (fun property => property.ref.node == some template.applies_to) then
        pure template.properties
      else throw s!"Template {template.name} does not apply to {entity.kind.name}"
  let declarations := inherited ++ additions
  let relation_path := Atom.Header.relations.ref.path
  if declarations.any (fun property =>
      property.ref.path.length > relation_path.length && property.ref.path.take relation_path.length == relation_path) then
    throw "Header.Relations keys must come from the Relation catalog"
  let relations := if declarations.any (·.ref.path == relation_path) then applicable_atom_relations lineage else []
  let references := relations.filterMap fun (relation, targets) =>
    if relation.authority == "SSOT" then some (compile_relation_reference lineage relation targets) else none
  let projected_relations := relations.filterMap fun (relation, _) =>
    if relation.authority == "Derived" then some relation.name else none
  let properties ← merge_properties lineage (declarations ++ references)
  for property in properties do
    validate_inherited_values entity family properties property
  let roots := (properties.filter (fun property => property.path.length == 1)).map fun property =>
    let bounds := property.rules.foldl (fun bounds rule =>
      (intersect_cardinality bounds.1 rule.occurrences, intersect_cardinality bounds.2 rule.values))
      (⟨0, none⟩, ⟨0, none⟩)
    { label := property.path.getLastD "", occurrences := bounds.1, values := bounds.2,
      derived := property.rules.any (·.authority == "Derived") : AtomRootProperty }
  if let some issue := atom_validation.check (roots.map (·.label), roots) then
    throw issue
  let some identity := inherited.find? (·.ref == atom_identity)
    | throw s!"{model_path atom_identity.path}: missing Property required by the Atom Model"
  let required := compile_property_rule Atom.Header.Identity.id string_value_codec
  unless identity.occurrences == required.occurrences && identity.values == required.values &&
      identity.format == required.format && identity.authority == required.authority do
    throw s!"{model_path atom_identity.path}: does not match the Atom identity declaration"
  for reference in [Atom.Header.Identity.node_kind.ref, Atom.Header.Identity.role.ref,
      Atom.Header.relations.ref] ++ atom_instance_constraint_properties do
    unless (inherited ++ references).any (·.ref == reference) do
      throw s!"{model_path reference.path}: missing Property required by the Atom Model"
  let instance_rules ← compile_inherited_instance_rules lineage (inherited ++ additions) entity.instance_rules
  return ⟨kind, family, lineage.contains ticket_asset_parent.source, template, properties, instance_rules,
    projected_relations⟩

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
        let occurrence_path := model_path (path ++ [occurrence.label])
        if path == Atom.Header.relations.ref.path && entity.projected_relations.contains occurrence.label then
          throw s!"{occurrence_path}: Derived Relation cannot be authored"
        throw s!"{occurrence_path}: unknown Property"
    for child in children do
      let child_path := model_path child.path
      let matching := occurrences.filter fun occurrence => occurrence.label == child.path.getLastD ""
      if child.rules.any (fun rule => rule.authority == "Derived") then
        unless matching.isEmpty do throw s!"{child_path}: Derived Property cannot be authored"
        continue
      for rule in child.rules do
        unless cardinality_allows rule.occurrences matching.size do
          throw s!"{child_path}: invalid Property occurrence count"
        for occurrence in matching do
          unless cardinality_allows rule.values occurrence.values.size do
            throw s!"{child_path}: invalid value count"
          for value in occurrence.values do
            (rule.accepts entity.family value).mapError (fun issue =>
              s!"{child_path}: {issue}")
      for occurrence in matching do
        validate_occurrences entity fuel child.path occurrence.children

private def instance_values (input : Json) : List String → Except String (Option (Array Json))
  | [] => .ok none
  | label :: rest => do
    let occurrences ← (← input.getArr?).mapM decode_occurrence
    match occurrences.filter (·.label == label) with
    | #[] => return none
    | #[occurrence] =>
      if rest.isEmpty then return some occurrence.values
      else instance_values occurrence.children rest
    | _ => throw s!"{label}: ambiguous Property occurrence"

private def validate_atom_role (family : AtomFamily) (kind : NodeRef) (input : Json) :
    Except String String := do
  let issue := "Header.Identity.Role: does not match the compiled entity"
  let some #[.str role] ← instance_values input Atom.Header.Identity.role.ref.path | throw issue
  unless (admitted_atom_roles family kind).contains role do
    throw issue
  return role

private def validate_instance_identity (entity : CompiledEntity) (input : Json) : Except String String := do
  unless (← instance_values input Atom.Header.Identity.node_kind.ref.path) == some #[.str atom.ref.name] do
    throw "Header.Identity.Node kind: expected Atom"
  validate_atom_role entity.family entity.kind input

private def validate_acyclic_atom_references (input : Json) : Except String Unit := do
  let some #[.str source_id] ← instance_values input Atom.Header.Identity.id.ref.path | return ()
  let version := (← instance_values input Atom.Header.Revision.version.ref.path).bind fun values =>
    values[0]?.bind (fun value => value.getNat?.toOption)
  for relation in relation_catalog do
    unless relation.acyclic && relation.authority == "SSOT" do continue
    let targets := relation.endpoints.filterMap fun pair =>
      if pair.source.level == .model_entities then none else some pair.target
    -- An untyped target of a mixed Atom/Component Relation needs external type information.
    unless !targets.isEmpty && targets.all (fun target =>
        target.level == .instances && !target.allowed_types.isEmpty && target.allowed_types.all atom_relation_endpoint_type &&
          [some "base_atom_id", some "exact_atom_revision"].contains target.reference_form) do continue
    let path := Atom.Header.relations.ref.path ++ [relation.name]
    if let some references ← instance_values input path then
      for value in references do
        let reference ← value.getStr?
        let names_source := targets.any fun target =>
          accepts_target_reference target reference &&
            (if target.reference_form == some "base_atom_id" then reference == source_id
             else version.any fun n => reference == s!"{source_id}@{n}" || reference == s!"{source_id}@{n}-draft")
        if names_source then throw s!"{model_path path}: acyclic Relation names its own source"

private def validate_instance_template (entity : CompiledEntity) (input : Json) : Except String Unit := do
  let template ← instance_values input Atom.Header.Directive.template.ref.path
  let role := atom_role entity.family entity.kind
  let template_matches := match entity.template, template with
    | none, none => !atom_role_requires_template role
    | some selected, none =>
      role == "Task" || (!atom_role_requires_template role && (selected.default || selected.allows_omission))
    | some selected, some #[.str token] => selected.accepts token
    | _, _ => false
  unless template_matches do
    throw "Header.Directive.Template: does not match the compiled entity"

private def validate_navigation_label (entity : CompiledEntity) (input : Json) : Except String Unit := do
  let label ← match ← instance_values input Atom.Header.Directive.Ticket.label.ref.path with
    | none => pure none
    | some #[.str label] => pure (some label)
    | _ => throw "Header.Directive.Ticket.Label: expected one String"
  unless ticket_role_label_admitted entity.family (entity.template.bind ticket_role) label do
    throw s!"Header.Directive.Ticket.Label: {ticket_navigation_label_constraint.name}"

private def atom_parent_target (input : Json) (relation : Relation) : Except String (Option String) := do
  let path := Atom.Header.relations.ref.path ++ [relation.name]
  let some values ← instance_values input path | return none
  let #[value] := values | throw s!"{model_path path}: expected one target"
  return some (← value.getStr?)

abbrev RelationKindResolver := Relation → String → Option NodeRef

abbrev ParentKindResolver := RelationKindResolver

private def validate_atom_parents (input : Json) (entity : CompiledEntity) (facts : List ModelRelationFact)
    (resolve_parent_kind : Option ParentKindResolver) : Except String Unit := do
  let component_id ← atom_parent_target input is_contained_by
  let atom_id ← atom_parent_target input is_child_of
  unless atom_parent_relations_admitted component_id atom_id do
    throw s!"Header.Relations: {atom_parent_relations_constraint.name}"
  unless component_declaration_container_admitted (entity.template.map (·.ref)) component_id do
    throw s!"Header.Relations: {component_declaration_container_constraint.name}"
  if let some reference := atom_id then
    let stable_id := if exact_atom_revision reference then (reference.splitOn "@").head! else reference
    if is_child_of.acyclic && (← instance_values input Atom.Header.Identity.id.ref.path) == some #[.str stable_id] then
      throw "Header.Relations.IS_CHILD_OF: an Atom cannot be its own parent"
  if let some resolve := resolve_parent_kind then
    for (relation, target) in [(is_contained_by, component_id), (is_child_of, atom_id)] do
      if let some reference := target then
        let some kind := resolve relation reference | throw s!"Header.Relations.{relation.name}: unresolved target {reference}"
        unless admits_parent_relation facts relation entity.kind kind do
          throw s!"Header.Relations.{relation.name}: refused endpoint types {entity.kind.name} and {kind.name}"

private def validate_resolved_relations (entity : CompiledEntity) (input : Json)
    (facts : List ModelRelationFact) (resolve : RelationKindResolver) : Except String Unit := do
  for relation in relation_catalog do
    if [is_contained_by.name, is_child_of.name].contains relation.name then continue
    let path := Atom.Header.relations.ref.path ++ [relation.name]
    if let some values ← instance_values input path then
      for value in values do
        let reference ← value.getStr?
        let some target := resolve relation reference | throw s!"{model_path path}: unresolved target {reference}"
        unless admits_instance_relation facts relation entity.kind target do
          throw s!"{model_path path}: refused endpoint types {entity.kind.name} and {target.name}"

private def validate_compiled_instance (entity : CompiledEntity) (input : Json)
    (facts : List ModelRelationFact := []) (resolve_parent_kind : Option ParentKindResolver := none)
    (resolve_relation_kind : Option RelationKindResolver := none) : Except String Unit := do
  validate_occurrences entity (entity.properties.length + 1) [] input
  let role ← validate_instance_identity entity input
  let abbreviation := role_midfix role
  let id_values ← instance_values input Atom.Header.Identity.id.ref.path
  let some #[.str id] := id_values | throw "Header.Identity.ID: expected one String"
  unless (id.splitOn "-")[1]? == some abbreviation do
    throw s!"Header.Identity.ID: expected Role abbreviation {abbreviation}"
  validate_acyclic_atom_references input
  match ← instance_values input Atom.Header.Revision.status.ref.path with
  | some #[.str status] =>
    let admission : Decidable
        (atom_status_constraint.holds (entity.family, status)) :=
      inferInstanceAs (Decidable (status ∈ allowed_atom_statuses entity.family))
    unless @decide _ admission do
      throw s!"Header.Revision.status: {atom_status_constraint.name}"
    let summary ← match ← instance_values input Atom.Content.summary.ref.path with
      | none => pure none
      | some #[.str text] => pure (some text)
      | _ => throw "Content.Summary: expected one String"
    unless atom_summary_status_admitted status summary do
      throw s!"Content.Summary: {atom_summary_status_constraint.name}"
    if entity.family == .ticket && !ticket_template_status_applicable entity.template status then
      throw "Header.Revision.status: the selected Ticket Template does not admit this Status"
  | _ => throw "Header.Revision.status: expected one Status"
  validate_instance_template entity input
  let template_ref := entity.template.map (·.ref)
  validate_atom_parents input entity facts (resolve_parent_kind.or resolve_relation_kind)
  if let some resolve := resolve_relation_kind then
    validate_resolved_relations entity input facts resolve
  let mut present_roles := []
  for role in atom_context_roles do
    if (← instance_values input role.ref.path).isSome then
      present_roles := role.ref :: present_roles
  unless atom_context_roles_admitted entity.family entity.is_asset present_roles do
    throw s!"Header.Directive: {atom_context_role_constraint.name}"
  let tier_ref := Atom.Header.Directive.Specification.tier.ref
  let viewpoint_ref := (atom_context_viewpoint entity.family).ref
  let tier ← match ← instance_values input tier_ref.path with
    | none => pure none
    | some #[value] => some <$> value.getInt?
    | _ => throw s!"{model_path tier_ref.path}: expected one integer"
  let viewpoint ← match ← instance_values input viewpoint_ref.path with
    | none => pure none
    | some #[.str value] => pure (some value)
    | _ => throw s!"{model_path viewpoint_ref.path}: expected one String"
  unless spec_tier_admitted entity.family template_ref tier do
    throw s!"{model_path tier_ref.path}: {spec_header_metadata_constraint.name}"
  unless spec_viewpoint_admitted entity.family template_ref viewpoint do
    throw s!"{model_path viewpoint_ref.path}: {spec_header_metadata_constraint.name}"
  validate_navigation_label entity input
  let target ← instance_values input Atom.Header.Directive.Ticket.target.ref.path
  let component ← instance_values input Atom.Header.Directive.Ticket.Target.component.ref.path
  let endpoint ← instance_values input Atom.Header.Directive.Ticket.Target.endpoint.ref.path
  unless ticket_target_admitted target.isSome component.isSome endpoint.isSome do
    throw s!"Header.Directive.Ticket.Target: {ticket_target_constraint.name}"
  for rule in entity.instance_rules do
    (rule.check input).mapError (fun issue => s!"{rule.scope.name}: {issue}")

def validate_model_entity (entity : ModelEntity) : Except String CompiledEntity := do
  let compiled ← compile_model_entity entity
  let refines_constraint_property := compiled.properties.any fun property =>
    property.rules.length > 1 && atom_instance_constraint_properties.any (·.path == property.path)
  if !compiled.instance_rules.isEmpty || refines_constraint_property then
    let some witness := entity.instance_witness
      | throw s!"{compiled.kind.name}: Instance Constraints require a joint witness"
    (validate_compiled_instance compiled witness).mapError (fun issue => s!"Invalid Model instance witness: {issue}")
  return compiled

def validate_entity_instance (entity : ModelEntity) (input : Json)
    (resolve_parent_kind : Option ParentKindResolver := none)
    (resolve_relation_kind : Option RelationKindResolver := none) : Except String Unit := do
  let compiled ← validate_model_entity entity
  validate_compiled_instance compiled input entity.parents resolve_parent_kind resolve_relation_kind

private def transition_basis (entity : ModelEntity) (revision : Json) :
    Except String (AtomFamily × LifecycleDeclaration) := do
  let lineage ← atom_kind_lineage entity.parents entity.kind
  let [binding] := atom_family_bindings.filter (fun binding => lineage.contains binding.node_ref.name)
    | throw s!"{entity.kind.name}: expected exactly one Atom family in its Model ancestry"
  let family := binding.family
  let (_, kind, _) ← resolve_atom_template family entity lineage
  let role ← validate_atom_role family kind revision
  let some lifecycle := find_atom_revision_lifecycle role
    | throw s!"{entity.kind.name}: expected exactly one Atom revision lifecycle for Role {role}"
  return (family, lifecycle)

private def check_transition_revision (edge : LifecycleTransition) (entity : ModelEntity)
    (revision : Json) (family : AtomFamily) (lifecycle : LifecycleDeclaration) : Except String Unit := do
  unless (← instance_values revision Atom.Header.Revision.status.ref.path) == some #[.str edge.to_status] do
    throw "Header.Revision.status: does not match the lifecycle destination"
  unless atom_revision_status_move family edge do
    throw "Header.Revision.status: a status move must go forward or stay within Current"
  unless find_lifecycle_transition lifecycle edge.from_status edge.to_status == some edge do
    throw s!"Header.Revision.status: transition does not match the declared lifecycle for Role {lifecycle.atom_role}"
  if transition_requires_revision_validation family edge then
    validate_entity_instance entity revision

def validate_transition_revision (edge : LifecycleTransition) (entity : ModelEntity)
    (revision : Json) : Except String Unit := do
  let (family, lifecycle) ← transition_basis entity revision
  check_transition_revision edge entity revision family lifecycle

private def clear_occurrence_value (input : Json) : List String → Except String Json
  | [] => pure input
  | label :: rest => do
    let entries ← input.getArr?
    return .arr (← entries.mapM fun entry => do
      let occurrence ← decode_occurrence entry
      if occurrence.label != label then return entry
      if rest.isEmpty then return .arr #[.str label, .arr #[], occurrence.children]
      let children ← clear_occurrence_value occurrence.children rest
      return .arr #[.str label, .arr occurrence.values, children])

structure LifecyclePopulationEntry where
  revision : AtomRevision
  summary : Option String
  role : String

private def validate_transition_population (population : List LifecyclePopulationEntry) :
    Except String Unit := do
  let revisions := population.map (·.revision)
  let roles := population.map fun item => (item.revision, item.role)
  let summaries := population.map fun item => (item.revision, item.summary)
  unless @decide (atom_revision_uniqueness.holds revisions) (by unfold atom_revision_uniqueness; infer_instance) do
    throw atom_revision_uniqueness.name
  unless @decide (current_atom_uniqueness.holds revisions) (by unfold current_atom_uniqueness; infer_instance) do
    throw current_atom_uniqueness.name
  unless @decide (atom_role_consistency.holds roles) (by unfold atom_role_consistency; infer_instance) do
    throw atom_role_consistency.name
  let summary_check : Decidable (atom_summary_consistency.holds summaries) := by
    unfold atom_summary_consistency
    refine @List.instDecidablePairwise _ _ ?_ summaries
    intro left right
    obtain ⟨left, _ | leftSummary⟩ := left
    all_goals obtain ⟨right, _ | rightSummary⟩ := right
    all_goals dsimp
    all_goals infer_instance
  unless @decide _ summary_check do
    throw atom_summary_consistency.name

def validate_lifecycle_destination (edge : LifecycleTransition) (entity : ModelEntity)
    (revision source_revision : Json) (source : AtomRevision) (population : List LifecyclePopulationEntry)
    (validate_formal : Json → Except String Unit)
    (replacement_links : List (String × Nat) := []) : Except String AtomRevision := do
  let (family, lifecycle) ← transition_basis entity revision
  check_transition_revision edge entity revision family lifecycle
  let status := Atom.Header.Revision.status.ref.path
  let id_path := Atom.Header.Identity.id.ref.path
  let version_path := Atom.Header.Revision.version.ref.path
  unless (← instance_values source_revision status) == some #[.str edge.from_status] do
    throw "Header.Revision.status: does not match the lifecycle source"
  unless (← instance_values source_revision id_path) == some #[.str source.atom_id] &&
      (← instance_values source_revision version_path) == some #[toJson source.version] do
    throw "Lifecycle source does not match the selected Atom ID and Version"
  let some #[.str destination_id] ← instance_values revision id_path
    | throw "Lifecycle destination must identify one Atom ID"
  let some #[encoded_version] ← instance_values revision version_path
    | throw "Lifecycle destination must identify one Version"
  let destination_version ← encoded_version.getNat?
  let rekey := destination_id != source.atom_id
  if rekey then
    let valid_id := match Atom.Header.Identity.id.value.rule with
      | some (.predicate accepts decision _) => @decide (accepts destination_id) (decision destination_id)
      | _ => false
    unless edge.archive_replaced_revisions && destination_version == 1 &&
        valid_id &&
        (destination_id.splitOn "-").head? == (source.atom_id.splitOn "-").head? &&
        (destination_id.splitOn "-")[1]? == some (role_midfix lifecycle.atom_role) &&
        !(population.any fun entry => entry.revision.atom_id == destination_id) do
      throw "A promotion can rekey only to a fresh ID in the same Project and Role at Version 1"
  else
    unless destination_version == source.version do throw "A status move must preserve the Version"
  let allowed_changes := if rekey then [status, id_path, version_path] else [status]
  let unchanged := fun input => allowed_changes.foldlM clear_occurrence_value input
  unless (← unchanged source_revision) == (← unchanged revision) do
    throw "A status move must preserve the other authored fields"
  let reference := exact_revision_ref source
  let [entry] := population.filter (fun row => exact_revision_ref row.revision == reference)
    | throw "Lifecycle source must identify one population revision"
  unless source.family == family && entry.revision.family == family && source.status == edge.from_status &&
      entry.revision.status == source.status && entry.role == lifecycle.atom_role do
    throw "Lifecycle source does not match its declared family, role and status"
  unless (← instance_values revision Atom.Content.summary.ref.path) ==
      entry.summary.map (fun summary => #[.str summary]) do
    throw "Lifecycle destination does not preserve the source Summary"
  if transition_requires_revision_validation family edge then validate_formal revision
  let archived ← replacement_archival_targets edge source replacement_links (population.map (·.revision))
  let destination : AtomRevision := ⟨destination_id, destination_version, family, edge.to_status⟩
  let after := population.map fun entry =>
    let ref := exact_revision_ref entry.revision
    if ref == reference then { entry with revision := destination }
    else if archived.contains ref then { entry with revision.status := "archived" }
    else entry
  validate_transition_population after
  return destination

def validate_lifecycle_transition (edge : LifecycleTransition) (entity : ModelEntity)
    (revision source_revision : Json) (source : AtomRevision) (population : List LifecyclePopulationEntry)
    (validate_formal : Json → Except String Unit)
    (replacement_links : List (String × Nat) := []) : Except String Unit :=
  (validate_lifecycle_destination edge entity revision source_revision source population validate_formal replacement_links).map
    (fun _ => ())

def verify_compiled_entities (parents : List ModelRelationFact)
    (properties : List CompiledPropertyRule) (model_config_templates : List AtomTemplate)
    (model_template_addresses : List String := []) : IO Unit := do
  -- Stage 2 checks the Model source templates. Their parent facts still govern Atom descendants.
  let candidates := parents.filterMap fun parent =>
    if parent.relation.name == is_narrower_than.name &&
        !abstract_atom_kinds.any (·.source == parent.source) && !model_template_addresses.contains parent.source then
      some ⟨parent.source⟩
    else none
  let mut count := 0
  for kind in candidates do
    if let .ok lineage := atom_kind_lineage parents kind then
      if atom_family_bindings.any (fun binding => lineage.contains binding.node_ref.name) then
        match validate_model_entity { kind, parents, properties, model_config_templates } with
        | .ok _ => count := count + 1
        | .error issue => throw (IO.userError s!"{kind.name}: {issue}")
  IO.println s!"PASS {count} compiled Atom entity schemas"

end Anechoic.Model
