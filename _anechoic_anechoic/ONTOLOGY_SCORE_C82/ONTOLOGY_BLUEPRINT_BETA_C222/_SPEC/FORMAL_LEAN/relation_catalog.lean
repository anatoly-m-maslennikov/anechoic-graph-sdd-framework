import anechoic_abstract_model

namespace Anechoic.RelationModel

open Anechoic.Model

-- IS_INSTANTIATION_OF
def is_instantiation_of : Relation where
  name := "IS_INSTANTIATION_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph/Node"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Node"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .metamodel_entities, allowed_types := ["Property"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Relation"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Relation"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .metamodel_entities, allowed_types := ["Graph/Axis", "Graph/Axis//Meta Axis"] } }
  ]
  definition := .ssot

def relation_model_parent (relation : Relation) : ModelRelationFact :=
  ⟨relation_model_id relation, is_instantiation_of, relation_classifier⟩

def is_instantiation_of_parent : ModelRelationFact :=
  relation_model_parent is_instantiation_of

-- contains_recursively
def contains_recursively : Relation where
  name := "contains_recursively"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "contains"

def contains_recursively_parent : ModelRelationFact :=
  relation_model_parent contains_recursively

-- is_recursively_contained_by
def is_recursively_contained_by := counterpart_relation "is_recursively_contained_by" contains_recursively

-- is_derived_from
def is_derived_from : Relation where
  name := "is_derived_from"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

def is_derived_from_parent : ModelRelationFact :=
  relation_model_parent is_derived_from

-- is_source_for
def is_source_for := counterpart_relation "is_source_for" is_derived_from

-- CARRIES_SSOT_FOR
def carries_ssot_for : Relation where
  name := "CARRIES_SSOT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], reference_form := some "exact_atom_revision" } },
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module//Asset", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Recorded//Event Record", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", "Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .target, other_count := some ⟨1, some 1⟩ }
  ]

def carries_ssot_for_parent : ModelRelationFact :=
  relation_model_parent carries_ssot_for

-- has_ssot_carrier
def has_ssot_carrier := counterpart_relation "has_ssot_carrier" carries_ssot_for

-- IS_PROPERTY_OF
def is_property_of : Relation where
  name := "IS_PROPERTY_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Node", "Property"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, other_count := some ⟨0, some 1⟩ }
  ]
  short_notations := [⟨.canonical, ".", .target_then_source⟩]

def is_property_of_parent : ModelRelationFact :=
  relation_model_parent is_property_of

-- has_property
def has_property := counterpart_relation "has_property" is_property_of

-- IS_NARROWER_THAN
def is_narrower_than : Relation where
  name := "IS_NARROWER_THAN"
  endpoints := [
    { source := { level := .model_entities }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  acyclic := true
  short_notations := [⟨.canonical, "<//", .source_then_target⟩]

def is_narrower_than_parent : ModelRelationFact :=
  relation_model_parent is_narrower_than

-- has_narrower
def has_narrower := counterpart_relation "has_narrower" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])

-- IS_INSTANCE_OF
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def is_instance_of_parent : ModelRelationFact :=
  relation_model_parent is_instance_of

-- has_instance
def has_instance := counterpart_relation "has_instance" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])

-- HAS_AXIS_VALUE
def has_axis_value : Relation where
  name := "HAS_AXIS_VALUE"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Actor", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis///Temporality/Continuant"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis///Temporality/Occurrent"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT"] } }
  ]
  definition := .ssot
  short_notations := [⟨.concern_path, ">|", .source_then_target⟩]
  axes := [("Functional", "no"), ("Transitive", "no")]

def has_axis_value_parent : ModelRelationFact :=
  relation_model_parent has_axis_value

-- is_axis_value_for
def is_axis_value_for := counterpart_relation "is_axis_value_for" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])

-- IS_CONTAINED_BY
def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Component"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ }
  ]

def is_contained_by_parent : ModelRelationFact :=
  relation_model_parent is_contained_by

-- contains
def contains := counterpart_relation "contains" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])

-- IS_BLOCKED_BY
def is_blocked_by : Relation where
  name := "IS_BLOCKED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  acyclic := true

def is_blocked_by_parent : ModelRelationFact :=
  relation_model_parent is_blocked_by

-- blocks
def blocks := counterpart_relation "blocks" is_blocked_by

-- IS_WORK_REPORT_FOR
def is_work_report_for : Relation where
  name := "IS_WORK_REPORT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Asset//Work Report"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket//Task"], reference_form := some "base_atom_id" } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .source, other_count := some ⟨1, some 1⟩ }
  ]

def is_work_report_for_parent : ModelRelationFact :=
  relation_model_parent is_work_report_for

-- has_work_report
def has_work_report := counterpart_relation "has_work_report" is_work_report_for

-- IS_CHILD_OF
def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Atom"] }
      target := { level := .instances, allowed_types := ["Atom"] } },
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ },
    { side := .source, applies_to := some "Component", other_count := some ⟨0, some 1⟩ }
  ]

def is_child_of_parent : ModelRelationFact :=
  relation_model_parent is_child_of

-- is_parent_of
def is_parent_of := counterpart_relation "is_parent_of" is_child_of

-- IS_REPLACEMENT_FOR
def is_replacement_for : Relation where
  name := "IS_REPLACEMENT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], reference_form := some "exact_atom_revision" } }
  ]
  definition := .ssot
  forbidden_status_pairs := [("active", "active")]

def is_replacement_for_parent : ModelRelationFact :=
  relation_model_parent is_replacement_for

-- is_replaced_by
def is_replaced_by := counterpart_relation "is_replaced_by" is_replacement_for

-- SERVES
def serves : Relation where
  name := "SERVES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal"] } }
  ]
  definition := .ssot

def serves_parent : ModelRelationFact :=
  relation_model_parent serves

-- is_served_by
def is_served_by := counterpart_relation "is_served_by" serves

-- CONTRIBUTES_TO
def contributes_to : Relation where
  name := "CONTRIBUTES_TO"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] } }
  ]
  definition := .ssot

def contributes_to_parent : ModelRelationFact :=
  relation_model_parent contributes_to

-- has_contribution
def has_contribution := counterpart_relation "has_contribution" contributes_to

-- IS_SOLUTION_FOR
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

def is_solution_for_parent : ModelRelationFact :=
  relation_model_parent is_solution_for

-- has_solution
def has_solution := counterpart_relation "has_solution" is_solution_for

-- ANSWERS
def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Component Manifest"] } }
  ]
  definition := .ssot

def answers_parent : ModelRelationFact :=
  relation_model_parent answers

-- is_answered_by
def is_answered_by := counterpart_relation "is_answered_by" answers

-- HAS_REALIZATION
def has_realization : Relation where
  name := "HAS_REALIZATION"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } }
  ]
  definition := .ssot

def has_realization_parent : ModelRelationFact :=
  relation_model_parent has_realization

-- is_realization_of
def is_realization_of := counterpart_relation "is_realization_of" has_realization

-- imports
def imports : Relation where
  name := "imports"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4861"

def imports_parent : ModelRelationFact :=
  relation_model_parent imports

-- is_imported_by
def is_imported_by := counterpart_relation "is_imported_by" imports

-- is_sibling_of
def is_sibling_of : Relation where
  name := "is_sibling_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4865"

def is_sibling_of_parent : ModelRelationFact :=
  relation_model_parent is_sibling_of

-- is_upstream_layer_for
def is_upstream_layer_for : Relation where
  name := "is_upstream_layer_for"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4866"

def is_upstream_layer_for_parent : ModelRelationFact :=
  relation_model_parent is_upstream_layer_for

-- is_downstream_layer_for
def is_downstream_layer_for := counterpart_relation "is_downstream_layer_for" is_upstream_layer_for

-- calls_api_of
def calls_api_of : Relation where
  name := "calls_api_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"

def calls_api_of_parent : ModelRelationFact :=
  relation_model_parent calls_api_of

-- has_api_caller
def has_api_caller := counterpart_relation "has_api_caller" calls_api_of

-- starts_process_of
def starts_process_of : Relation where
  name := "starts_process_of"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4870"

def starts_process_of_parent : ModelRelationFact :=
  relation_model_parent starts_process_of

-- has_process_started_by
def has_process_started_by := counterpart_relation "has_process_started_by" starts_process_of

-- reads_state_owned_by
def reads_state_owned_by : Relation where
  name := "reads_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4872"

def reads_state_owned_by_parent : ModelRelationFact :=
  relation_model_parent reads_state_owned_by

-- has_state_reader
def has_state_reader := counterpart_relation "has_state_reader" reads_state_owned_by

-- writes_state_owned_by
def writes_state_owned_by : Relation where
  name := "writes_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"

def writes_state_owned_by_parent : ModelRelationFact :=
  relation_model_parent writes_state_owned_by

-- has_state_writer
def has_state_writer := counterpart_relation "has_state_writer" writes_state_owned_by

-- publishes_events_consumed_by
def publishes_events_consumed_by : Relation where
  name := "publishes_events_consumed_by"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"

def publishes_events_consumed_by_parent : ModelRelationFact :=
  relation_model_parent publishes_events_consumed_by

-- consumes_events_published_by
def consumes_events_published_by := counterpart_relation "consumes_events_published_by" publishes_events_consumed_by

-- APPLIES
def applies : Relation where
  name := "APPLIES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] } }
  ]
  definition := .ssot

def applies_parent : ModelRelationFact :=
  relation_model_parent applies

-- is_applied_by
def is_applied_by := counterpart_relation "is_applied_by" applies

-- has_instantiation
def has_instantiation := counterpart_relation "has_instantiation" is_instantiation_of
  (short_notations := [⟨.canonical, "///", .source_then_target⟩])

-- has_formal_spec
def has_formal_spec : Relation where
  name := "has_formal_spec"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := {
        level := .instances
        allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"]
        reference_form := some "atom_id_version_section"
      } }
  ]
  definition := .from_evidence "Component Formal Spec References"

def has_formal_spec_parent : ModelRelationFact :=
  relation_model_parent has_formal_spec

-- has_endpoints
def has_endpoints : Relation where
  name := "has_endpoints"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["API Endpoint"] } }
  ]
  definition := .from_evidence "Component Endpoint References"

def has_endpoints_parent : ModelRelationFact :=
  relation_model_parent has_endpoints

-- IS_CONSTRAINT_FOR
def is_constraint_for : Relation where
  name := "IS_CONSTRAINT_FOR"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["PopulationConstraint"] }
      target := { level := .model_entities, allowed_types := ["Node"] } }
  ]
  definition := .ssot

def is_constraint_for_parent : ModelRelationFact :=
  relation_model_parent is_constraint_for

def relation_catalog : List Relation := [
  contains_recursively,
  is_recursively_contained_by.source,
  is_derived_from,
  is_source_for.source,
  carries_ssot_for,
  has_ssot_carrier.source,
  is_property_of,
  has_property.source,
  is_narrower_than,
  has_narrower.source,
  is_instance_of,
  has_instance.source,
  has_axis_value,
  is_axis_value_for.source,
  is_contained_by,
  contains.source,
  is_blocked_by,
  blocks.source,
  is_work_report_for,
  has_work_report.source,
  is_child_of,
  is_parent_of.source,
  is_replacement_for,
  is_replaced_by.source,
  serves,
  is_served_by.source,
  contributes_to,
  has_contribution.source,
  is_solution_for,
  has_solution.source,
  answers,
  is_answered_by.source,
  has_realization,
  is_realization_of.source,
  imports,
  is_imported_by.source,
  is_sibling_of,
  is_upstream_layer_for,
  is_downstream_layer_for.source,
  calls_api_of,
  has_api_caller.source,
  starts_process_of,
  has_process_started_by.source,
  reads_state_owned_by,
  has_state_reader.source,
  writes_state_owned_by,
  has_state_writer.source,
  publishes_events_consumed_by,
  consumes_events_published_by.source,
  applies,
  is_applied_by.source,
  is_instantiation_of,
  has_instantiation.source,
  has_formal_spec,
  has_endpoints,
  is_constraint_for
]

example (reverse : RelationCounterpart) :
    reverse.model_id = (relation_model_parent reverse.original).source := rfl

example (reverse : RelationCounterpart) :
    reverse.source.endpoints =
      reverse.original.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (reverse : RelationCounterpart) (facts : RelationFacts) (source target : String) :
    (match reverse.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts reverse.original.name target source := Iff.rfl

example : blocks.source.name = "blocks" ∧ blocks.original.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = "Derived" ∧
    is_recursively_contained_by.original.authority = "Derived" := ⟨rfl, rfl⟩

example : contains_recursively.definition = .transitive_closure_of contains.source.name := rfl

example : is_property_of.endpoints = [
    ⟨{level := .model_entities, allowed_types := ["Property"]},
      {level := .model_entities, allowed_types := ["Node", "Property"]}⟩] := rfl

example : is_property_of.endpoint_constraints =
    [{side := .source, other_count := some ⟨0, some 1⟩}] := rfl

example : is_contained_by.endpoint_constraints =
    [{ side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ }] := rfl

example : contains.source.endpoint_constraints =
    is_contained_by.endpoint_constraints.map
      (fun rule => {rule with side := rule.side.reverse}) := rfl

example : is_child_of.endpoint_constraints =
    [{ side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ },
     { side := .source, applies_to := some "Component", other_count := some ⟨0, some 1⟩ }] := rfl

example : is_parent_of.source.endpoint_constraints =
    is_child_of.endpoint_constraints.map (fun rule => {rule with side := rule.side.reverse}) := rfl

example : [is_contained_by, contains.source, is_child_of, is_parent_of.source].map Relation.authority =
    ["SSOT", "Derived", "SSOT", "Derived"] := rfl

example : has_ssot_carrier.source.endpoint_constraints =
    [{side := .source, other_count := some ⟨1, some 1⟩}] := rfl

example : is_recursively_contained_by.model_id = contains_recursively_parent.source ∧
    contains_recursively_parent.relation.name = "IS_INSTANTIATION_OF" ∧
    contains_recursively_parent.target = relation_classifier := ⟨rfl, rfl, rfl⟩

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

example : (ShortNotation.mk .canonical "." .target_then_source).endpoints "x" "y" =
    ("y", "x") := rfl

example : (ShortNotation.mk .canonical "/" .source_then_target).endpoints "x" "y" =
    ("x", "y") := rfl

#guard is_contained_by.acyclic && is_child_of.acyclic

end Anechoic.RelationModel
