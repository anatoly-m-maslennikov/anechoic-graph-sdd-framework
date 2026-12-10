---
Atom Family: SPEC
Atom ID: AN-S-5694
Concern:
  Subject: Relation
  Path: Graph
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5694@1
State:
  Status: archived
  Version: 2
---

## Summary

Relation Manifest

## Meaning

A Relation has one source and one target.
Its Manifest lists allowed source–target pairs once in the Model.
Each end admits Model entities, instances referenced by ID, or both.
Child Manifests declare their own Model containment or parentage. The instance permissions on these Relations govern Structure instances.
The order of allowed types at an endpoint does not change which types it admits.
Each allowed pair has a Source Domain and a Target Domain. Each observed endpoint has one value.
Model declarations have domain Model. Structure instances use their resolved domain or Instance for a generic or unresolved type.
A counterpart reverses each pair. Other applicable Axes describe the Relation itself.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5691
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5787
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5795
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

def relation_parent : ModelRelationFact :=
  ⟨relation_classifier, is_contained_by, "Graph"⟩

def instance_endpoint_domain (parents : Std.HashMap String (String × String))
    (template_domain : String → Option InstanceDomain) (classifier : String) : InstanceDomain := Id.run do
  let mut current := classifier
  let mut inherits_family := true
  for _ in [:parents.size + 1] do
    let some (parent, relation) := parents[current]? | return .generic
    if current == realization.ref.name then return .realization
    if inherits_family then
      if let some domain := template_domain current then return domain
      if current == spec_atom_family.1.name then return .spec
      if current == ticket_atom_family.1.name then return .ticket
    unless [is_narrower_than.name, is_contained_by.name, is_child_of.name].contains relation do
      return .generic
    inherits_family := inherits_family && relation == is_narrower_than.name
    current := parent
  return .generic
```
