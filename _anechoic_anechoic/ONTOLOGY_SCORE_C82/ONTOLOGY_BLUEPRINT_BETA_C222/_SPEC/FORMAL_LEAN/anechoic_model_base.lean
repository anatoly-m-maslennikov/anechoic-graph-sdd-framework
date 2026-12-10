import Lean

namespace Anechoic.RelationModel

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel

namespace Anechoic.RelationModel

structure Cardinality where
  minimum : Nat
  maximum : Option Nat
  deriving DecidableEq, Repr

end Anechoic.RelationModel

namespace Anechoic.RelationModel

inductive EndpointLevel where
  | model_entities | instances | model_entities_or_instances
  deriving DecidableEq, Repr

structure Endpoint where
  level : EndpointLevel
  allowed_types : List String := []
  reference_form : Option String := none
  deriving DecidableEq, Repr

inductive InstanceDomain where
  | generic | spec | ticket | realization
  deriving DecidableEq, Repr

def InstanceDomain.label : InstanceDomain → String
  | .generic => "Instance"
  | .spec => "Spec"
  | .ticket => "Ticket"
  | .realization => "Realization"

def endpoint_domain_values : List String :=
  "Model" :: ([.generic, .spec, .ticket, .realization] : List InstanceDomain).map InstanceDomain.label

def Endpoint.possible_domains (endpoint : Endpoint) (classify : String → InstanceDomain) : List String :=
  let instance_domains := match endpoint.allowed_types with
    | [] => [InstanceDomain.generic.label]
    | types => (types.map (fun type => (classify type).label)).eraseDups.mergeSort
  match endpoint.level with
  | .model_entities => ["Model"]
  | .instances => instance_domains
  | .model_entities_or_instances => "Model" :: instance_domains

structure EndpointPair where
  source : Endpoint
  target : Endpoint
  deriving DecidableEq, Repr

inductive EndpointSide where
  | source | target
  deriving DecidableEq, Repr

def EndpointSide.reverse : EndpointSide → EndpointSide
  | .source => .target
  | .target => .source

structure EndpointConstraint where
  side : EndpointSide
  applies_to : Option String := none
  allowed_other_types : Option (List String) := none
  other_count : Option Cardinality := none
  deriving DecidableEq, Repr

abbrev RelationFacts := String → String → String → Prop

inductive RelationDefinition where
  | ssot
  | from_evidence (governing_spec : String)
  | transitive_closure_of (relation : String)
  | derived (holds : RelationFacts → String → String → Prop)

inductive NotationContext where
  | canonical | concern_path
  deriving DecidableEq, Repr

inductive NotationOperandOrder where
  | source_then_target | target_then_source
  deriving DecidableEq, Repr

structure ShortNotation where
  context : NotationContext
  symbol : String
  operand_order : NotationOperandOrder
  deriving DecidableEq, Repr

def ShortNotation.endpoints (entry : ShortNotation) (left right : α) : α × α :=
  match entry.operand_order with
  | .source_then_target => (left, right)
  | .target_then_source => (right, left)

structure Relation where
  name : String
  endpoints : List EndpointPair
  definition : RelationDefinition
  acyclic : Bool := false
  endpoint_constraints : List EndpointConstraint := []
  forbidden_status_pairs : List (String × String) := []
  short_notations : List ShortNotation := []
  axes : List (String × String) := []

def Relation.authority (relation : Relation) : String :=
  match relation.definition with
  | .ssot => "SSOT"
  | _ => "Derived"

def relation_classifier : String := "Graph/Relation"

def EndpointSide.axis_subject : EndpointSide → String
  | .source => relation_classifier ++ ".endpoints.source"
  | .target => relation_classifier ++ ".endpoints.target"

def relation_instance_id (relation : Relation) : String :=
  relation_classifier ++ "$" ++ relation.name

structure RelationCounterpart where
  name : String
  original : Relation
  short_notations : List ShortNotation

def RelationCounterpart.model_id (counterpart : RelationCounterpart) : String :=
  relation_instance_id counterpart.original

def RelationCounterpart.source (counterpart : RelationCounterpart) : Relation :=
  let original := counterpart.original
  { name := counterpart.name
    endpoints := original.endpoints.map (fun pair => ⟨pair.target, pair.source⟩)
    definition := .derived (fun facts source target => facts original.name target source)
    acyclic := original.acyclic
    endpoint_constraints := original.endpoint_constraints.map
      (fun rule => { rule with side := rule.side.reverse })
    forbidden_status_pairs := original.forbidden_status_pairs.map
      (fun (source, target) => (target, source))
    short_notations := counterpart.short_notations
    axes := original.axes }

def counterpart_relation (name : String) (original : Relation)
    (short_notations : List ShortNotation := []) : RelationCounterpart :=
  ⟨name, original, short_notations⟩

end Anechoic.RelationModel

namespace Anechoic.Model

open Anechoic.RelationModel

inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr

example : ([TemplateScope.model, .project, .ticket, .project_config] : List TemplateScope).Nodup := by decide

inductive ValidationScope where
  | model | real

abbrev ValidationScope.Result : ValidationScope → Type
  | .model => Option String
  | .real => Prop

structure Validation (scope : ValidationScope) (Subject : Type u) where
  check : Subject → scope.Result

def Validation.require (condition : Bool) (issue : String) : ValidationScope.Result .model :=
  if condition then none else some issue

theorem require_accepts_true (issue : String) :
    Validation.require true issue = none := rfl

theorem require_reports_false (issue : String) :
    Validation.require false issue = some issue := rfl

def check_manifest_value {Subject : Type u} (validation : Validation .model Subject)
    (value : Subject) (origin : String) : IO Unit := do
  if let some issue := validation.check value then
    throw (IO.userError s!"{origin}: {issue}")

structure ModelRelationFact where
  source : String
  relation : Relation
  target : String

inductive ValueRule (Format : Type) where
  | open_list
  | closed_list (values : List Format)
  | predicate (accepts : Format → Prop) (decision : DecidablePred accepts)
      (witness : Option Format := none)

structure ValueDeclaration where
  cardinality : Cardinality
  format : Type := Empty
  rule : Option (ValueRule format) := none
  authority : Option String := none

def ValueDeclaration.allows (declaration : ValueDeclaration) (value : declaration.format)
    (open_values : List declaration.format := []) : Prop :=
  match declaration.rule with
  | none => True
  | some .open_list => value ∈ open_values
  | some (.closed_list values) => value ∈ values
  | some (.predicate accepts _ _) => accepts value

structure ManifestAxes where
  authority : String
  ontology_level : String

structure Manifest where
  name : String
  parent : String
  parent_relation : Relation
  axes : ManifestAxes

def model_parentage_separator : String := " is_parent_of "

def Manifest.parent_fact (manifest : Manifest) : ModelRelationFact :=
  let separator := match manifest.parent_relation.name with
    | "IS_CONTAINED_BY" => "/"
    | "IS_CHILD_OF" => model_parentage_separator
    | "IS_INSTANCE_OF" => "$"
    | _ => "//"
  ⟨manifest.parent ++ separator ++ manifest.name, manifest.parent_relation, manifest.parent⟩

def manifest_validation : Validation .model Manifest where
  check := fun manifest =>
    Validation.require (!manifest.name.trimAscii.isEmpty && !manifest.name.contains '/' &&
      !manifest.name.contains model_parentage_separator)
      "Manifest name must be one nonblank label" <|>
    Validation.require (!manifest.parent.trimAscii.isEmpty) "Manifest parent must not be blank" <|>
    Validation.require (authority_values.contains manifest.axes.authority)
      "Manifest Authority must be SSOT or Derived" <|>
    Validation.require (["Model", "Project"].contains manifest.axes.ontology_level)
      "Manifest Ontology Level must be Model or Project" <|>
    Validation.require (["IS_CONTAINED_BY", "IS_CHILD_OF", "IS_NARROWER_THAN", "IS_INSTANCE_OF"].contains manifest.parent_relation.name)
      "Manifest parent relation must be containment, parentage, narrowing, or instance membership"

structure Model where
  name : String
  address : String

def model_manifest_validation : Validation .model Model where
  check := fun model =>
    Validation.require (!model.name.trimAscii.isEmpty && !model.address.trimAscii.isEmpty)
      "Model name and address must not be blank"

structure ProjectModel (project_name : String) (shared_model : Model) where
  inherits : Model
  inherits_shared_model : inherits = shared_model := by rfl

def ProjectModel.name {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  project_name ++ " Model"

def ProjectModel.address {project_name : String} {shared_model : Model}
    (_project_model : ProjectModel project_name shared_model) : String :=
  "ProjectModel"

def project_model_manifest_validation {project_name : String} {shared_model : Model} :
    Validation .model (ProjectModel project_name shared_model) where
  check := fun _ =>
    Validation.require (!project_name.trimAscii.isEmpty) "Project Model owner must not be blank"

structure Project (shared_model : Model) where
  project_name : String
  project_model : Option (ProjectModel project_name shared_model) := none

def Project.name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_name ++ " Project"

def Project.effective_model_name {shared_model : Model} (project : Project shared_model) : String :=
  project.project_model.elim shared_model.name ProjectModel.name

def project_manifest_validation {shared_model : Model} :
    Validation .model (Project shared_model) where
  check := fun project =>
    Validation.require (!project.project_name.trimAscii.isEmpty) "Project name must not be blank"

theorem project_uses_shared_model_without_project_model {shared_model : Model}
    (project : Project shared_model) (absent : project.project_model = none) :
    project.effective_model_name = shared_model.name := by
  simp [Project.effective_model_name, absent]

structure Graph where
  name : String

def graph_manifest_validation : Validation .model Graph where
  check := fun graph =>
    Validation.require (!graph.name.trimAscii.isEmpty) "Graph name must not be blank"

structure NodeRef where
  name : String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : String

def node_manifest_validation : Validation .model Node where
  check := fun node =>
    Validation.require (!node.ref.name.trimAscii.isEmpty) "Node name must not be blank" <|>
    Validation.require (authority_values.contains node.authority) "Node Authority must be SSOT or Derived" <|>
    Validation.require (node.properties.all fun name => !name.trimAscii.isEmpty)
      "root Property names must not be blank" <|>
    Validation.require (node.properties.all fun name => !name.contains '.')
      "root Properties must be labels without a nested path" <|>
    Validation.require (decide node.properties.Nodup) "root Property names must be unique"

structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

def PropertyRef.child (owner : PropertyRef) (name : String) : PropertyRef :=
  ⟨owner.node, owner.path ++ [name]⟩

structure Property where
  name : String

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)
  deriving DecidableEq

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global
  deriving DecidableEq

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality := ⟨0, some 1⟩
  value : ValueDeclaration
  after : Option PropertyRef := none

structure AllowedValue (property : PropertyManifest) where
  value : property.value.format
  open_list : property.value.rule = some .open_list

def PropertyManifest.allows (property : PropertyManifest) (value : property.value.format)
    (extensions : List (AllowedValue property) := []) : Prop :=
  property.value.allows value (extensions.map (·.value))

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => owner.child manifest.property.name

def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

def cardinality_validation (bounds : Cardinality) : Validation .real Nat where
  check := fun count => cardinality_allows bounds count = true

def property_occurrence_validation (property : PropertyManifest) : Validation .real Nat :=
  cardinality_validation property.cardinality

theorem PropertyManifest.owner_is_not_self (manifest : PropertyManifest) (owner : PropertyRef)
    (bound : manifest.subject = .owned (.property owner)) : manifest.ref ≠ owner := by
  intro same
  have lengths := congrArg (fun ref : PropertyRef => ref.path.length) same
  simp [PropertyManifest.ref, PropertyRef.child, bound] at lengths

def property_namespace (property : PropertyManifest) : Lean.Name :=
  match property.subject with
  | .global => `Anechoic.Model
  | .owned (.node node) => Lean.Name.str `Anechoic.Model node.name
  | .owned (.property owner) =>
    let root := owner.node.elim `Anechoic.Model (fun node => Lean.Name.str `Anechoic.Model node.name)
    owner.path.foldl Lean.Name.str root

def property_name_validation : Validation .model String where
  check := fun name =>
    Validation.require (!name.trimAscii.isEmpty) "Property name must not be empty or blank"

def property_cardinality_validation : Validation .model Cardinality where
  check := fun cardinality =>
    Validation.require (cardinality.maximum.all (fun maximum => decide (cardinality.minimum ≤ maximum)))
      "cardinality minimum exceeds maximum"

private def named_property_occurrence_limit (bounds : Cardinality) : Option String :=
  Validation.require (bounds.maximum.any (fun upper => upper ≤ 1))
    "A named Property can occur at most once per owner"

def property_occurrence_bounds_validation : Validation .model Cardinality where
  check := fun bounds => property_cardinality_validation.check bounds <|> named_property_occurrence_limit bounds

def property_values_validation (property : PropertyManifest)
    (extensions : List (AllowedValue property) := []) :
    Validation .real (List property.value.format) where
  check := fun values =>
    (cardinality_validation property.value.cardinality).check values.length ∧
      ∀ value ∈ values, property.allows value extensions

def property_manifest_validation : Validation .model (List Lean.Name) where
  check := fun declarations =>
    if let some command := declarations.find? (fun kind => kind != `Lean.Parser.Command.definition) then
      some (s!"{command} is not permitted in a Property Manifest. Only declare the Property here.")
    else if declarations.length != 1 then
      some s!"expected exactly one Property definition, found {declarations.length}"
    else none

structure PatternManifest (Rule : Type) where
  name : String
  rules : List Rule

def pattern_manifest_validation {Rule : Type} : Validation .model (PatternManifest Rule) where
  check := fun pattern =>
    Validation.require (!pattern.name.trimAscii.isEmpty) "Pattern name must not be blank" <|>
    Validation.require (!pattern.rules.isEmpty) "Pattern must declare at least one rule"

instance : Coe PropertyRef PropertySubject where
  coe ref := .owned (.property ref)

def PropertySubject.path : PropertySubject → List String
  | .owned (.property ref) => ref.path
  | .owned (.node _) | .global => []

structure PropertyPattern where
  owner : PropertySubject
  names : List String
  cardinality : Cardinality := ⟨0, none⟩

def PropertyPattern.accepts (pattern : PropertyPattern) (property : PropertyManifest) : Bool :=
  decide (property.subject = pattern.owner) && pattern.names.contains property.property.name

def PropertyManifest.toPropertyPattern (property : PropertyManifest) : PropertyPattern :=
  ⟨property.subject, [property.property.name], property.cardinality⟩

def property_pattern_validation : Validation .model PropertyPattern where
  check := fun pattern =>
    let has_owner := match pattern.owner with
      | .global => true
      | .owned (.node node) => !node.name.trimAscii.isEmpty
      | .owned (.property ref) => !ref.path.isEmpty
    Validation.require has_owner "Property Pattern must name its owner" <|>
    property_cardinality_validation.check pattern.cardinality <|>
    Validation.require
      (pattern.names.all (fun name => (property_name_validation.check name).isNone) && decide pattern.names.Nodup)
      "Property Pattern names must be distinct and nonblank"

def named_property_pattern_validation : Validation .model PropertyPattern where
  check := fun pattern =>
    property_pattern_validation.check pattern <|>
    Validation.require (pattern.names.length == 1) "A named Property must declare exactly one name" <|>
    named_property_occurrence_limit pattern.cardinality

def property_declaration_validation : Validation .model PropertyManifest where
  check := fun property =>
    named_property_pattern_validation.check property.toPropertyPattern <|>
    property_cardinality_validation.check property.value.cardinality <|>
    Validation.require (property.value.authority.all authority_values.contains)
      "Property value Authority must be SSOT or Derived"

def allowed_value_validation {property : PropertyManifest} :
    Validation .model (AllowedValue property) where
  check := fun _ => property_declaration_validation.check property

def property_pattern_catalog_issue (patterns : List PropertyPattern)
    (properties : List PropertyManifest) (nodes : List Node := []) : Option String := do
  for pattern in patterns do
    match pattern.owner with
    | .global => pure ()
    | .owned (.node ref) =>
      unless nodes.any (·.ref == ref) do return s!"Unknown Property Pattern owner {ref.name}"
    | .owned (.property ref) =>
      unless properties.any (·.ref == ref) do return s!"Unknown Property Pattern owner {ref.path}"
  if !(decide (patterns.map PropertyPattern.owner).Nodup) then
    return "Multiple Property Patterns for one owner"
  if let some property := properties.find? (fun property =>
      patterns.any fun pattern => decide (property.subject = pattern.owner) && !pattern.accepts property) then
    return s!"Property Pattern refuses {property.ref.path}"
  none

def axis_obligatoriness_values : List String := ["Mandatory", "Optional"]

structure AxisAssignments where
  obligatoriness : String
  authority : String

structure AxisManifest where
  name : String
  axes : AxisAssignments
  rule : Option (ValueRule String) := none
  applies_to : Option (List String) := none

def AxisManifest.cardinality (axis : AxisManifest) : Cardinality :=
  if axis.axes.obligatoriness == "Mandatory" then exactly 1 else ⟨0, some 1⟩

def AxisManifest.value (axis : AxisManifest) : ValueDeclaration where
  format := String
  rule := axis.rule
  cardinality := exactly 1
  authority := some axis.axes.authority

def axis_manifest_validation : Validation .model AxisManifest where
  check := fun axis =>
    Validation.require (!axis.name.trimAscii.isEmpty) "Axis name must not be blank" <|>
    Validation.require (axis_obligatoriness_values.contains axis.axes.obligatoriness)
      "Axis Obligatoriness must be Mandatory or Optional" <|>
    Validation.require (authority_values.contains axis.axes.authority)
      "Axis Authority must be SSOT or Derived" <|>
    Validation.require
      (axis.applies_to.all fun paths =>
        !paths.isEmpty && paths.all (fun path => !path.trimAscii.isEmpty) && decide paths.Nodup)
      "Axis applicability must list distinct nonblank paths"

def axis_assignment_validation (axis : AxisManifest) :
    Validation .real (Option String) where
  check := fun assignment =>
    match assignment with
    | none => axis.axes.obligatoriness = "Optional"
    | some value => axis.value.allows value

inductive ConstraintScope where
  | model | instance | population

structure InstanceConstraint (Instance : Type) where
  name : String
  properties : List PropertyManifest
  holds : Instance → Prop
  uses_distinct_properties :
    2 ≤ properties.length ∧ (properties.map PropertyManifest.ref).Nodup := by decide

def instance_constraint_validation {Instance : Type} :
    Validation .model (InstanceConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Instance Constraint name must not be blank"

structure PopulationConstraint (Instance : Type) where
  name : String
  holds : List Instance → Prop

inductive LifecycleEffect where
  | change_status | promote
  deriving DecidableEq, Repr

structure LifecycleTransition where
  from_status : String
  to_status : String
  effect : LifecycleEffect
  validate_revision : Bool := false
  deriving DecidableEq, Repr

structure LifecycleManifest where
  subject : String
  statuses : List String
  initial_status : String
  transitions : List LifecycleTransition
  default_promotion_status : Option String := none

def lifecycle_manifest_validation : Validation .model LifecycleManifest where
  check := fun lifecycle =>
    Validation.require (!lifecycle.subject.trimAscii.isEmpty) "Lifecycle subject must not be blank" <|>
    Validation.require (decide lifecycle.statuses.Nodup && lifecycle.statuses.all (fun status =>
      !status.trimAscii.isEmpty)) "Lifecycle Status names must be distinct and nonblank" <|>
    Validation.require (lifecycle.statuses.contains lifecycle.initial_status)
      "The initial Status must belong to the lifecycle" <|>
    Validation.require (lifecycle.transitions.all (fun edge =>
      edge.from_status != edge.to_status && lifecycle.statuses.contains edge.from_status &&
      lifecycle.statuses.contains edge.to_status)) "Transitions must use distinct declared Statuses" <|>
    Validation.require (decide (lifecycle.transitions.map (fun edge =>
      (edge.from_status, edge.to_status))).Nodup) "A Status transition can be declared only once" <|>
    Validation.require (lifecycle.default_promotion_status.all (fun target =>
      lifecycle.transitions.any (fun edge =>
        edge.from_status == lifecycle.initial_status && edge.to_status == target && edge.effect == .promote)))
      "The default promotion must leave the initial Status along a declared promotion"


theorem constraint_scopes_are_distinct (same : ConstraintScope.model = .instance ∨
    ConstraintScope.model = .population ∨ ConstraintScope.instance = .population) : False := by
  rcases same with same | same | same <;> cases same

theorem instance_constraint_has_multiple_properties {Instance : Type}
    (constraint : InstanceConstraint Instance) :
    2 ≤ (constraint.properties.map PropertyManifest.ref).length := by
  simpa using constraint.uses_distinct_properties.1

def population_constraint_validation {Instance : Type} :
    Validation .model (PopulationConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Population Constraint name must not be blank"

theorem property_pattern_accepts_only_declared_names (pattern : PropertyPattern)
    (property : PropertyManifest) (accepted : pattern.accepts property = true) :
    property.subject = pattern.owner ∧ property.property.name ∈ pattern.names := by
  simpa [PropertyPattern.accepts] using accepted

end Anechoic.Model

namespace Anechoic.RelationModel

open Anechoic.Model

private def valid_relation_name (relation : Relation) : Bool :=
  let letter := if relation.authority == "SSOT" then Char.isUpper else Char.isLower
  (relation.name.splitOn "_").all fun word =>
    match word.toList with
    | [] => false
    | first :: rest => letter first && rest.all (fun char => letter char || char.isDigit)

def relation_manifest_validation : Validation .model Relation where
  check := fun relation =>
    let endpointKey (endpoint : Endpoint) : Endpoint :=
      { endpoint with allowed_types := endpoint.allowed_types.eraseDups.mergeSort }
    let pairs : List EndpointPair := relation.endpoints.map fun pair =>
      ⟨endpointKey pair.source, endpointKey pair.target⟩
    Validation.require (valid_relation_name relation)
      "SSOT Relation names use UPPER_SNAKE_CASE and Derived Relation names use lower_snake_case" <|>
    Validation.require (!pairs.isEmpty && decide pairs.Nodup)
      "Relation endpoint pairs must be present and distinct" <|>
    Validation.require
      (relation.endpoint_constraints.all fun constraint =>
        constraint.other_count.all fun count => count.maximum.all fun upper =>
          decide (count.minimum ≤ upper))
      "Relation endpoint cardinality minimum exceeds maximum" <|>
    Validation.require (relation.short_notations.all fun entry => !entry.symbol.trimAscii.isEmpty)
      "Relation notation must not be blank" <|>
    Validation.require (decide (relation.axes.map Prod.fst).Nodup)
      "A Relation can assign an Axis only once"

end Anechoic.RelationModel

namespace Anechoic.RelationModel

open Anechoic.Model

def counterpart_manifest_validation : Validation .model RelationCounterpart where
  check := fun counterpart =>
    relation_manifest_validation.check counterpart.source <|>
    relation_manifest_validation.check counterpart.original <|>
    Validation.require (counterpart.source.name != counterpart.original.name)
      "Counterpart must have a distinct Relation name"

end Anechoic.RelationModel
