## Summary

Relation Manifest

## Meaning

A Relation has one source and one target.
Its Manifest lists allowed source–target pairs once in the Model.
Each end admits Model entities, instances referenced by ID, or both.
Child Manifests declare their own Model containment or parentage. The instance permissions on these Relations govern Structure instances.
The order of allowed types at an endpoint does not change which types it admits.
A Relation can assign an applicable Axis once. Its value must satisfy the Axis rule.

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

def relation_classifier : String := "Graph/Relation"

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

def relation_parent : ModelRelationFact :=
  ⟨relation_classifier, is_contained_by, "Graph"⟩
```
