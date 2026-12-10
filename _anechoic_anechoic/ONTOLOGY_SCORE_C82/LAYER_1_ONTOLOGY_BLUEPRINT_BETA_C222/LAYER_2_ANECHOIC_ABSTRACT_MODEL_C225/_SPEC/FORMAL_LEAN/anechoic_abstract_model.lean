import lean_edsl

namespace Anechoic.RelationModel

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel

namespace Anechoic.RelationModel

inductive EndpointLevel where
  | metamodel_entities | model_entities | instances | model_entities_or_instances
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
  "Metamodel" :: "Model" :: ([.generic, .spec, .ticket, .realization] : List InstanceDomain).map InstanceDomain.label

def Endpoint.possible_domains (endpoint : Endpoint) (classify : String → InstanceDomain) : List String :=
  let instance_domains := match endpoint.allowed_types with
    | [] => [InstanceDomain.generic.label]
    | types => (types.map (fun type => (classify type).label)).eraseDups.mergeSort
  match endpoint.level with
  | .metamodel_entities => ["Metamodel"]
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

def Relation.same_ssot_definition (canonical actual : Relation) : Bool :=
  canonical.authority == "SSOT" && actual.authority == "SSOT" &&
    canonical.name == actual.name && canonical.endpoints == actual.endpoints &&
    canonical.acyclic == actual.acyclic &&
    canonical.endpoint_constraints == actual.endpoint_constraints &&
    canonical.forbidden_status_pairs == actual.forbidden_status_pairs &&
    canonical.short_notations == actual.short_notations && canonical.axes == actual.axes

def relation_classifier : String := "Graph/Relation"

def EndpointSide.axis_subject : EndpointSide → String
  | .source => relation_classifier ++ ".endpoints.source"
  | .target => relation_classifier ++ ".endpoints.target"

def relation_model_id (relation : Relation) : String :=
  relation_classifier ++ "///" ++ relation.name

structure RelationCounterpart where
  name : String
  original : Relation
  short_notations : List ShortNotation

def RelationCounterpart.model_id (counterpart : RelationCounterpart) : String :=
  relation_model_id counterpart.original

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
    axes := original.axes.filter (·.1 != "Authority") }

def counterpart_relation (name : String) (original : Relation)
    (short_notations : List ShortNotation := []) : RelationCounterpart :=
  ⟨name, original, short_notations⟩

end Anechoic.RelationModel

namespace Anechoic.Model

open Anechoic.RelationModel

structure ModelRelationFact where
  source : String
  relation : Relation
  target : String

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
    Validation.require (relation.axes.all fun (name, value) =>
      name != "Authority" || value == relation.authority)
      "Relation Authority must agree with its definition" <|>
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
