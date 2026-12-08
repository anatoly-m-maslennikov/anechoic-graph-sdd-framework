# Relation Manifest

## Meaning

A Relation has one source and one target.
Its Manifest lists allowed source–target pairs once in the Model.
Each end admits Model entities, instances referenced by ID, or both.

## Formal Manifest

```lean
namespace Anechoic.RelationModel

inductive EndpointLevel where
  | model_entities | instances | model_entities_or_instances
  deriving DecidableEq, Repr

structure Endpoint where
  level : EndpointLevel
  allowed_types : List String := []
  reference_form : Option String := none
  deriving DecidableEq, Repr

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

structure IsCounterpartOf where
  source : Relation
  target : Relation
  source_is_derived : source.authority = "Derived"

def counterpart_relation (name : String) (original : Relation)
    (axes : List (String × String) := original.axes)
    (short_notations : List ShortNotation := []) : IsCounterpartOf where
  source := {
    name := name
    endpoints := original.endpoints.map (fun pair => ⟨pair.target, pair.source⟩)
    definition := .derived (fun facts source target => facts original.name target source)
    acyclic := original.acyclic
    endpoint_constraints := original.endpoint_constraints.map
      (fun rule => { rule with side := rule.side.reverse })
    forbidden_status_pairs := original.forbidden_status_pairs.map
      (fun (source, target) => (target, source))
    short_notations := short_notations
    axes := axes
  }
  target := original
  source_is_derived := rfl

end Anechoic.RelationModel
```

```lean
def relation_parent : ModelRelationFact :=
  ⟨"Graph/Relation", is_contained_by, "Graph"⟩
```

## Formal Validation

```lean
example : blocks.source.name = "BLOCKS" ∧ blocks.target.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = "Derived" ∧
    is_recursively_contained_by.target.authority = "Derived" := ⟨rfl, rfl⟩

example : is_property_of.endpoints = [
    ⟨{level := .model_entities, allowed_types := ["Property"]},
      {level := .model_entities, allowed_types := ["Node", "Property"]}⟩] := rfl

example : is_property_of.endpoint_constraints =
    [{side := .source, other_count := some ⟨0, some 1⟩}] := rfl

#guard is_contained_by.endpoint_constraints.any fun rule =>
  rule.side == .source && rule.applies_to ==
    some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom" &&
    rule.other_count == some ⟨1, some 1⟩

example : contains.source.endpoint_constraints =
    is_contained_by.endpoint_constraints.map
      (fun rule => {rule with side := rule.side.reverse}) := rfl

#guard is_child_of.endpoints.length == 2

example : has_ssot_carrier.source.endpoint_constraints =
    [{side := .source, other_count := some ⟨1, some 1⟩}] := rfl

example : is_counterpart_of.authority = "SSOT" := rfl

example : is_counterpart_of.endpoints =
    [{source := {level := .model_entities, allowed_types := ["Derived Relation"]},
      target := {level := .model_entities, allowed_types := ["Relation"]}}] := rfl

example : contains.source.short_notations =
    [⟨.canonical, "/", .source_then_target⟩] := rfl

example : has_narrower.source.short_notations =
    [⟨.canonical, "//", .source_then_target⟩] := rfl

example : is_narrower_than.short_notations =
    [⟨.canonical, "<//", .source_then_target⟩] := rfl

example : is_property_of.short_notations =
    [⟨.canonical, ".", .target_then_source⟩] := rfl

example : is_property_of.authority = "SSOT" := rfl

example : is_contained_by.short_notations = [] := rfl
example : is_instance_of.short_notations =
    [⟨.canonical, "<$", .source_then_target⟩] := rfl

example : has_instance.source.short_notations =
    [⟨.canonical, "$", .source_then_target⟩] := rfl
example : has_property.source.short_notations = [] := rfl

example : has_axis_value.short_notations =
    [⟨.concern_path, ">|", .source_then_target⟩] := rfl

example : is_axis_value_for.source.short_notations =
    [⟨.concern_path, "|<", .source_then_target⟩] := rfl

example : is_counterpart_of.short_notations = [] := rfl

example : (ShortNotation.mk .canonical "." .target_then_source).endpoints "x" "y" =
    ("y", "x") := rfl

example : (ShortNotation.mk .canonical "/" .source_then_target).endpoints "x" "y" =
    ("x", "y") := rfl

#guard contains.source.endpoints.any fun pair =>
  pair.source.level == .model_entities &&
    pair.source.allowed_types.contains "Graph" && pair.target.allowed_types.contains "Property"
```

```lean
example : Anechoic.RelationModel.is_blocked_by.endpoints.map (·.target.reference_form) =
    [some "base_atom_id"] := rfl

example : Anechoic.RelationModel.is_blocked_by.endpoints.map
    (fun pair => (pair.source.allowed_types, pair.target.allowed_types)) =
  [([ticket_atom_parent.source], [ticket_atom_parent.source])] := rfl
```

```lean
example : is_contained_by.endpoints.any (fun pair =>
    pair.source.allowed_types.contains "Graph/Lens") = false := by decide

example : has_axis_value.endpoints.any (fun pair =>
    pair.source.allowed_types.contains actor_parent.source) = true := by decide

example : has_axis_value.endpoints.any (fun pair =>
    pair.source.allowed_types.contains "Graph/Node//Actor") = false := by decide
```

```lean
namespace Anechoic.RelationModel

open Anechoic.Model

def relation_manifest_validation : Validation .model Relation where
  check := fun relation =>
    Validation.require (!relation.name.trimAscii.isEmpty) "Relation name must not be blank" <|>
    Validation.require (!relation.endpoints.isEmpty && decide relation.endpoints.Nodup)
      "Relation endpoint pairs must be present and distinct" <|>
    Validation.require
      (relation.endpoint_constraints.all fun constraint =>
        constraint.other_count.all fun count => count.maximum.all fun upper =>
          decide (count.minimum ≤ upper))
      "Relation endpoint cardinality minimum exceeds maximum" <|>
    Validation.require (relation.short_notations.all fun entry => !entry.symbol.trimAscii.isEmpty)
      "Relation notation must not be blank"

end Anechoic.RelationModel
```

```lean
namespace Anechoic.RelationModel

open Anechoic.Model

def counterpart_manifest_validation : Validation .model IsCounterpartOf where
  check := fun counterpart =>
    relation_manifest_validation.check counterpart.source <|>
    relation_manifest_validation.check counterpart.target <|>
    Validation.require (counterpart.source.name != counterpart.target.name)
      "Counterpart must have a distinct Relation name" <|>
    Validation.require
      (counterpart.source.endpoints == counterpart.target.endpoints.map (fun pair => ⟨pair.target, pair.source⟩))
      "Counterpart endpoint pairs must reverse the original"

end Anechoic.RelationModel
```
