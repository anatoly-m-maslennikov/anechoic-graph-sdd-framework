import anechoic_model_base

namespace Anechoic.RelationModel

open Anechoic.Model

-- IS_INSTANCE_OF
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis", "Graph/Axis//Meta Axis"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Relation"] }
      target := { level := .model_entities, allowed_types := ["Graph/Relation"] } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def relation_instance_parent (relation : Relation) : ModelRelationFact :=
  ⟨relation_instance_id relation, is_instance_of, relation_classifier⟩

def is_instance_of_parent : ModelRelationFact :=
  relation_instance_parent is_instance_of

#guard (relation_manifest_validation.check is_instance_of).isNone

-- CONTAINS_RECURSIVELY
def contains_recursively : Relation where
  name := "CONTAINS_RECURSIVELY"
  endpoints := [
    { source := { level := .model_entities_or_instances }
      target := { level := .model_entities_or_instances } }
  ]
  definition := .transitive_closure_of "CONTAINS"

def contains_recursively_parent : ModelRelationFact :=
  relation_instance_parent contains_recursively

#guard (relation_manifest_validation.check contains_recursively).isNone

-- IS_RECURSIVELY_CONTAINED_BY
def is_recursively_contained_by := counterpart_relation "IS_RECURSIVELY_CONTAINED_BY" contains_recursively

#guard (relation_manifest_validation.check is_recursively_contained_by.source).isNone

theorem is_recursively_contained_by_shares_model_identity :
    is_recursively_contained_by.model_id = contains_recursively_parent.source := rfl

theorem is_recursively_contained_by_reverses_endpoint_pairs :
    is_recursively_contained_by.source.endpoints =
      contains_recursively.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_recursively_contained_by_reverses_contains_recursively (facts : RelationFacts) (source target : String) :
    (match is_recursively_contained_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts contains_recursively.name target source := Iff.rfl

-- IS_DERIVED_FROM
def is_derived_from : Relation where
  name := "IS_DERIVED_FROM"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//Derived"] }
      target := { level := .instances, allowed_types := ["Carrier"], reference_form := some "exact_source_content_version" } }
  ]
  definition := .from_evidence "AN-S-2680"

def is_derived_from_parent : ModelRelationFact :=
  relation_instance_parent is_derived_from

#guard (relation_manifest_validation.check is_derived_from).isNone

-- IS_SOURCE_FOR
def is_source_for := counterpart_relation "IS_SOURCE_FOR" is_derived_from

#guard (relation_manifest_validation.check is_source_for.source).isNone

theorem is_source_for_shares_model_identity :
    is_source_for.model_id = is_derived_from_parent.source := rfl

theorem is_source_for_reverses_endpoint_pairs :
    is_source_for.source.endpoints =
      is_derived_from.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_source_for_reverses_is_derived_from (facts : RelationFacts) (source target : String) :
    (match is_source_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_derived_from.name target source := Iff.rfl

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
  relation_instance_parent carries_ssot_for

#guard (relation_manifest_validation.check carries_ssot_for).isNone

-- HAS_SSOT_CARRIER
def has_ssot_carrier := counterpart_relation "HAS_SSOT_CARRIER" carries_ssot_for

#guard (relation_manifest_validation.check has_ssot_carrier.source).isNone

theorem has_ssot_carrier_shares_model_identity :
    has_ssot_carrier.model_id = carries_ssot_for_parent.source := rfl

theorem has_ssot_carrier_reverses_endpoint_pairs :
    has_ssot_carrier.source.endpoints =
      carries_ssot_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_ssot_carrier_reverses_carries_ssot_for (facts : RelationFacts) (source target : String) :
    (match has_ssot_carrier.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts carries_ssot_for.name target source := Iff.rfl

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
  relation_instance_parent is_property_of

#guard (relation_manifest_validation.check is_property_of).isNone

-- HAS_PROPERTY
def has_property := counterpart_relation "HAS_PROPERTY" is_property_of

#guard (relation_manifest_validation.check has_property.source).isNone

theorem has_property_shares_model_identity :
    has_property.model_id = is_property_of_parent.source := rfl

theorem has_property_reverses_endpoint_pairs :
    has_property.source.endpoints =
      is_property_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_property_reverses_is_property_of (facts : RelationFacts) (source target : String) :
    (match has_property.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_property_of.name target source := Iff.rfl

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
  relation_instance_parent is_narrower_than

#guard (relation_manifest_validation.check is_narrower_than).isNone

-- HAS_NARROWER
def has_narrower := counterpart_relation "HAS_NARROWER" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])

#guard (relation_manifest_validation.check has_narrower.source).isNone

theorem has_narrower_shares_model_identity :
    has_narrower.model_id = is_narrower_than_parent.source := rfl

theorem has_narrower_reverses_endpoint_pairs :
    has_narrower.source.endpoints =
      is_narrower_than.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_narrower_reverses_is_narrower_than (facts : RelationFacts) (source target : String) :
    (match has_narrower.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_narrower_than.name target source := Iff.rfl

-- HAS_INSTANCE
def has_instance := counterpart_relation "HAS_INSTANCE" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])

#guard (relation_manifest_validation.check has_instance.source).isNone

theorem has_instance_shares_model_identity :
    has_instance.model_id = is_instance_of_parent.source := rfl

theorem has_instance_reverses_endpoint_pairs :
    has_instance.source.endpoints =
      is_instance_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_instance_reverses_is_instance_of (facts : RelationFacts) (source target : String) :
    (match has_instance.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_instance_of.name target source := Iff.rfl

-- HAS_AXIS_VALUE
def has_axis_value : Relation where
  name := "HAS_AXIS_VALUE"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Actor", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality/Continuant"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality/Occurrent"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", "Graph/Node//Artifact//SSOT//Recorded//Event Record"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT"] } }
  ]
  definition := .ssot
  short_notations := [⟨.concern_path, ">|", .source_then_target⟩]
  axes := [("Functional", "no"), ("Transitive", "no")]

def has_axis_value_parent : ModelRelationFact :=
  relation_instance_parent has_axis_value

#guard (relation_manifest_validation.check has_axis_value).isNone

-- IS_AXIS_VALUE_FOR
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])

#guard (relation_manifest_validation.check is_axis_value_for.source).isNone

theorem is_axis_value_for_shares_model_identity :
    is_axis_value_for.model_id = has_axis_value_parent.source := rfl

theorem is_axis_value_for_reverses_endpoint_pairs :
    is_axis_value_for.source.endpoints =
      has_axis_value.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_axis_value_for_reverses_has_axis_value (facts : RelationFacts) (source target : String) :
    (match is_axis_value_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts has_axis_value.name target source := Iff.rfl

-- IS_CONTAINED_BY
def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph", "Carrier", "Actor", "Model/Anechoic Lean eDSL"] }
      target := { level := .model_entities, allowed_types := ["Model"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node", "Graph/Relation", "Graph/Axis"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem", "Carrier/Database"] }
      target := { level := .model_entities, allowed_types := ["Carrier"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem/Folder", "Carrier/Filesystem/File"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Filesystem"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Database/Database Record"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Database"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality/Continuant", "Graph/Axis$Temporality/Occurrent"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts", "Graph/Node//Artifact//SSOT//Prescribed/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Companion Container"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts", "Graph/Node//Artifact//SSOT//Realization/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } },
    { source := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes", "Model/Anechoic Lean eDSL/Functions"] }
      target := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL"] } },
    { source := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes/Format", "Model/Anechoic Lean eDSL/Classes/Cardinality"] }
      target := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] }
      target := { level := .model_entities, allowed_types := ["ProjectModel"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Component Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Entry Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ }
  ]

def is_contained_by_parent : ModelRelationFact :=
  relation_instance_parent is_contained_by

#guard (relation_manifest_validation.check is_contained_by).isNone

-- CONTAINS
def contains := counterpart_relation "CONTAINS" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])

#guard (relation_manifest_validation.check contains.source).isNone

theorem contains_shares_model_identity :
    contains.model_id = is_contained_by_parent.source := rfl

theorem contains_reverses_endpoint_pairs :
    contains.source.endpoints =
      is_contained_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem contains_reverses_is_contained_by (facts : RelationFacts) (source target : String) :
    (match contains.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_contained_by.name target source := Iff.rfl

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
  relation_instance_parent is_blocked_by

#guard (relation_manifest_validation.check is_blocked_by).isNone

-- BLOCKS
def blocks := counterpart_relation "BLOCKS" is_blocked_by

#guard (relation_manifest_validation.check blocks.source).isNone

theorem blocks_shares_model_identity :
    blocks.model_id = is_blocked_by_parent.source := rfl

theorem blocks_reverses_endpoint_pairs :
    blocks.source.endpoints =
      is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem blocks_reverses_is_blocked_by (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_blocked_by.name target source := Iff.rfl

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
  relation_instance_parent is_work_report_for

#guard (relation_manifest_validation.check is_work_report_for).isNone

-- HAS_WORK_REPORT
def has_work_report := counterpart_relation "HAS_WORK_REPORT" is_work_report_for

#guard (relation_manifest_validation.check has_work_report.source).isNone

theorem has_work_report_shares_model_identity :
    has_work_report.model_id = is_work_report_for_parent.source := rfl

theorem has_work_report_reverses_endpoint_pairs :
    has_work_report.source.endpoints =
      is_work_report_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_work_report_reverses_is_work_report_for (facts : RelationFacts) (source target : String) :
    (match has_work_report.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_work_report_for.name target source := Iff.rfl

-- IS_CHILD_OF
def is_child_of : Relation where
  name := "IS_CHILD_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ }
  ]

def is_child_of_parent : ModelRelationFact :=
  relation_instance_parent is_child_of

#guard (relation_manifest_validation.check is_child_of).isNone

-- IS_PARENT_FOR
def is_parent_for := counterpart_relation "IS_PARENT_FOR" is_child_of

#guard (relation_manifest_validation.check is_parent_for.source).isNone

theorem is_parent_for_shares_model_identity :
    is_parent_for.model_id = is_child_of_parent.source := rfl

theorem is_parent_for_reverses_endpoint_pairs :
    is_parent_for.source.endpoints =
      is_child_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_parent_for_reverses_is_child_of (facts : RelationFacts) (source target : String) :
    (match is_parent_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_child_of.name target source := Iff.rfl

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
  relation_instance_parent is_replacement_for

#guard (relation_manifest_validation.check is_replacement_for).isNone

-- IS_REPLACED_BY
def is_replaced_by := counterpart_relation "IS_REPLACED_BY" is_replacement_for

#guard (relation_manifest_validation.check is_replaced_by.source).isNone

theorem is_replaced_by_shares_model_identity :
    is_replaced_by.model_id = is_replacement_for_parent.source := rfl

theorem is_replaced_by_reverses_endpoint_pairs :
    is_replaced_by.source.endpoints =
      is_replacement_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_replaced_by_reverses_is_replacement_for (facts : RelationFacts) (source target : String) :
    (match is_replaced_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_replacement_for.name target source := Iff.rfl

-- SERVES
def serves : Relation where
  name := "SERVES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal"] } }
  ]
  definition := .ssot

def serves_parent : ModelRelationFact :=
  relation_instance_parent serves

#guard (relation_manifest_validation.check serves).isNone

-- IS_SERVED_BY
def is_served_by := counterpart_relation "IS_SERVED_BY" serves

#guard (relation_manifest_validation.check is_served_by.source).isNone

theorem is_served_by_shares_model_identity :
    is_served_by.model_id = serves_parent.source := rfl

theorem is_served_by_reverses_endpoint_pairs :
    is_served_by.source.endpoints =
      serves.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_served_by_reverses_serves (facts : RelationFacts) (source target : String) :
    (match is_served_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts serves.name target source := Iff.rfl

-- CONTRIBUTES_TO
def contributes_to : Relation where
  name := "CONTRIBUTES_TO"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification"] } }
  ]
  definition := .ssot

def contributes_to_parent : ModelRelationFact :=
  relation_instance_parent contributes_to

#guard (relation_manifest_validation.check contributes_to).isNone

-- HAS_CONTRIBUTION
def has_contribution := counterpart_relation "HAS_CONTRIBUTION" contributes_to

#guard (relation_manifest_validation.check has_contribution.source).isNone

theorem has_contribution_shares_model_identity :
    has_contribution.model_id = contributes_to_parent.source := rfl

theorem has_contribution_reverses_endpoint_pairs :
    has_contribution.source.endpoints =
      contributes_to.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_contribution_reverses_contributes_to (facts : RelationFacts) (source target : String) :
    (match has_contribution.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts contributes_to.name target source := Iff.rfl

-- IS_SOLUTION_FOR
def is_solution_for : Relation where
  name := "IS_SOLUTION_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract"] } }
  ]
  definition := .ssot

def is_solution_for_parent : ModelRelationFact :=
  relation_instance_parent is_solution_for

#guard (relation_manifest_validation.check is_solution_for).isNone

-- HAS_SOLUTION
def has_solution := counterpart_relation "HAS_SOLUTION" is_solution_for

#guard (relation_manifest_validation.check has_solution.source).isNone

theorem has_solution_shares_model_identity :
    has_solution.model_id = is_solution_for_parent.source := rfl

theorem has_solution_reverses_endpoint_pairs :
    has_solution.source.endpoints =
      is_solution_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_solution_reverses_is_solution_for (facts : RelationFacts) (source target : String) :
    (match has_solution.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_solution_for.name target source := Iff.rfl

-- ANSWERS
def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Component Manifest"] } }
  ]
  definition := .ssot

def answers_parent : ModelRelationFact :=
  relation_instance_parent answers

#guard (relation_manifest_validation.check answers).isNone

-- IS_ANSWERED_BY
def is_answered_by := counterpart_relation "IS_ANSWERED_BY" answers

#guard (relation_manifest_validation.check is_answered_by.source).isNone

theorem is_answered_by_shares_model_identity :
    is_answered_by.model_id = answers_parent.source := rfl

theorem is_answered_by_reverses_endpoint_pairs :
    is_answered_by.source.endpoints =
      answers.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_answered_by_reverses_answers (facts : RelationFacts) (source target : String) :
    (match is_answered_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts answers.name target source := Iff.rfl

-- HAS_REALIZATION
def has_realization : Relation where
  name := "HAS_REALIZATION"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } }
  ]
  definition := .ssot

def has_realization_parent : ModelRelationFact :=
  relation_instance_parent has_realization

#guard (relation_manifest_validation.check has_realization).isNone

-- IS_REALIZATION_OF
def is_realization_of := counterpart_relation "IS_REALIZATION_OF" has_realization

#guard (relation_manifest_validation.check is_realization_of.source).isNone

theorem is_realization_of_shares_model_identity :
    is_realization_of.model_id = has_realization_parent.source := rfl

theorem is_realization_of_reverses_endpoint_pairs :
    is_realization_of.source.endpoints =
      has_realization.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_realization_of_reverses_has_realization (facts : RelationFacts) (source target : String) :
    (match is_realization_of.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts has_realization.name target source := Iff.rfl

-- IMPORTS
def imports : Relation where
  name := "IMPORTS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4861"

def imports_parent : ModelRelationFact :=
  relation_instance_parent imports

#guard (relation_manifest_validation.check imports).isNone

-- IS_IMPORTED_BY
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports

#guard (relation_manifest_validation.check is_imported_by.source).isNone

theorem is_imported_by_shares_model_identity :
    is_imported_by.model_id = imports_parent.source := rfl

theorem is_imported_by_reverses_endpoint_pairs :
    is_imported_by.source.endpoints =
      imports.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_imported_by_reverses_imports (facts : RelationFacts) (source target : String) :
    (match is_imported_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts imports.name target source := Iff.rfl

-- IS_SIBLING_OF
def is_sibling_of : Relation where
  name := "IS_SIBLING_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4865"

def is_sibling_of_parent : ModelRelationFact :=
  relation_instance_parent is_sibling_of

#guard (relation_manifest_validation.check is_sibling_of).isNone

-- IS_UPSTREAM_LAYER_FOR
def is_upstream_layer_for : Relation where
  name := "IS_UPSTREAM_LAYER_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4866"

def is_upstream_layer_for_parent : ModelRelationFact :=
  relation_instance_parent is_upstream_layer_for

#guard (relation_manifest_validation.check is_upstream_layer_for).isNone

-- IS_DOWNSTREAM_LAYER_FOR
def is_downstream_layer_for := counterpart_relation "IS_DOWNSTREAM_LAYER_FOR" is_upstream_layer_for

#guard (relation_manifest_validation.check is_downstream_layer_for.source).isNone

theorem is_downstream_layer_for_shares_model_identity :
    is_downstream_layer_for.model_id = is_upstream_layer_for_parent.source := rfl

theorem is_downstream_layer_for_reverses_endpoint_pairs :
    is_downstream_layer_for.source.endpoints =
      is_upstream_layer_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_downstream_layer_for_reverses_is_upstream_layer_for (facts : RelationFacts) (source target : String) :
    (match is_downstream_layer_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_upstream_layer_for.name target source := Iff.rfl

-- CALLS_API_OF
def calls_api_of : Relation where
  name := "CALLS_API_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4868"

def calls_api_of_parent : ModelRelationFact :=
  relation_instance_parent calls_api_of

#guard (relation_manifest_validation.check calls_api_of).isNone

-- HAS_API_CALLER
def has_api_caller := counterpart_relation "HAS_API_CALLER" calls_api_of

#guard (relation_manifest_validation.check has_api_caller.source).isNone

theorem has_api_caller_shares_model_identity :
    has_api_caller.model_id = calls_api_of_parent.source := rfl

theorem has_api_caller_reverses_endpoint_pairs :
    has_api_caller.source.endpoints =
      calls_api_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_api_caller_reverses_calls_api_of (facts : RelationFacts) (source target : String) :
    (match has_api_caller.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts calls_api_of.name target source := Iff.rfl

-- STARTS_PROCESS_OF
def starts_process_of : Relation where
  name := "STARTS_PROCESS_OF"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4870"

def starts_process_of_parent : ModelRelationFact :=
  relation_instance_parent starts_process_of

#guard (relation_manifest_validation.check starts_process_of).isNone

-- HAS_PROCESS_STARTED_BY
def has_process_started_by := counterpart_relation "HAS_PROCESS_STARTED_BY" starts_process_of

#guard (relation_manifest_validation.check has_process_started_by.source).isNone

theorem has_process_started_by_shares_model_identity :
    has_process_started_by.model_id = starts_process_of_parent.source := rfl

theorem has_process_started_by_reverses_endpoint_pairs :
    has_process_started_by.source.endpoints =
      starts_process_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_process_started_by_reverses_starts_process_of (facts : RelationFacts) (source target : String) :
    (match has_process_started_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts starts_process_of.name target source := Iff.rfl

-- READS_STATE_OWNED_BY
def reads_state_owned_by : Relation where
  name := "READS_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4872"

def reads_state_owned_by_parent : ModelRelationFact :=
  relation_instance_parent reads_state_owned_by

#guard (relation_manifest_validation.check reads_state_owned_by).isNone

-- HAS_STATE_READER
def has_state_reader := counterpart_relation "HAS_STATE_READER" reads_state_owned_by

#guard (relation_manifest_validation.check has_state_reader.source).isNone

theorem has_state_reader_shares_model_identity :
    has_state_reader.model_id = reads_state_owned_by_parent.source := rfl

theorem has_state_reader_reverses_endpoint_pairs :
    has_state_reader.source.endpoints =
      reads_state_owned_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_state_reader_reverses_reads_state_owned_by (facts : RelationFacts) (source target : String) :
    (match has_state_reader.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts reads_state_owned_by.name target source := Iff.rfl

-- WRITES_STATE_OWNED_BY
def writes_state_owned_by : Relation where
  name := "WRITES_STATE_OWNED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4874"

def writes_state_owned_by_parent : ModelRelationFact :=
  relation_instance_parent writes_state_owned_by

#guard (relation_manifest_validation.check writes_state_owned_by).isNone

-- HAS_STATE_WRITER
def has_state_writer := counterpart_relation "HAS_STATE_WRITER" writes_state_owned_by

#guard (relation_manifest_validation.check has_state_writer.source).isNone

theorem has_state_writer_shares_model_identity :
    has_state_writer.model_id = writes_state_owned_by_parent.source := rfl

theorem has_state_writer_reverses_endpoint_pairs :
    has_state_writer.source.endpoints =
      writes_state_owned_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_state_writer_reverses_writes_state_owned_by (facts : RelationFacts) (source target : String) :
    (match has_state_writer.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts writes_state_owned_by.name target source := Iff.rfl

-- PUBLISHES_EVENTS_CONSUMED_BY
def publishes_events_consumed_by : Relation where
  name := "PUBLISHES_EVENTS_CONSUMED_BY"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] } }
  ]
  definition := .from_evidence "AN-S-4876"

def publishes_events_consumed_by_parent : ModelRelationFact :=
  relation_instance_parent publishes_events_consumed_by

#guard (relation_manifest_validation.check publishes_events_consumed_by).isNone

-- CONSUMES_EVENTS_PUBLISHED_BY
def consumes_events_published_by := counterpart_relation "CONSUMES_EVENTS_PUBLISHED_BY" publishes_events_consumed_by

#guard (relation_manifest_validation.check consumes_events_published_by.source).isNone

theorem consumes_events_published_by_shares_model_identity :
    consumes_events_published_by.model_id = publishes_events_consumed_by_parent.source := rfl

theorem consumes_events_published_by_reverses_endpoint_pairs :
    consumes_events_published_by.source.endpoints =
      publishes_events_consumed_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem consumes_events_published_by_reverses_publishes_events_consumed_by (facts : RelationFacts) (source target : String) :
    (match consumes_events_published_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts publishes_events_consumed_by.name target source := Iff.rfl

-- APPLIES
def applies : Relation where
  name := "APPLIES"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] } }
  ]
  definition := .ssot

def applies_parent : ModelRelationFact :=
  relation_instance_parent applies

#guard (relation_manifest_validation.check applies).isNone

-- IS_APPLIED_BY
def is_applied_by := counterpart_relation "IS_APPLIED_BY" applies

#guard (relation_manifest_validation.check is_applied_by.source).isNone

theorem is_applied_by_shares_model_identity :
    is_applied_by.model_id = applies_parent.source := rfl

theorem is_applied_by_reverses_endpoint_pairs :
    is_applied_by.source.endpoints =
      applies.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_applied_by_reverses_applies (facts : RelationFacts) (source target : String) :
    (match is_applied_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts applies.name target source := Iff.rfl

-- HAS_FORMAL_SPEC
def has_formal_spec : Relation where
  name := "HAS_FORMAL_SPEC"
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
  relation_instance_parent has_formal_spec

#guard (relation_manifest_validation.check has_formal_spec).isNone

-- HAS_ENDPOINTS
def has_endpoints : Relation where
  name := "HAS_ENDPOINTS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["API Endpoint"] } }
  ]
  definition := .from_evidence "Component Endpoint References"

def has_endpoints_parent : ModelRelationFact :=
  relation_instance_parent has_endpoints

#guard (relation_manifest_validation.check has_endpoints).isNone

-- IS_CONSTRAINT_FOR
def is_constraint_for : Relation where
  name := "IS_CONSTRAINT_FOR"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["PopulationConstraint"] }
      target := { level := .model_entities, allowed_types := ["Node"] } }
  ]
  definition := .ssot

def is_constraint_for_parent : ModelRelationFact :=
  relation_instance_parent is_constraint_for

#guard (relation_manifest_validation.check is_constraint_for).isNone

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
  is_parent_for.source,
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
  has_formal_spec,
  has_endpoints,
  is_constraint_for
]

example : blocks.source.name = "BLOCKS" ∧ blocks.original.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = "Derived" ∧
    is_recursively_contained_by.original.authority = "Derived" := ⟨rfl, rfl⟩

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

example : is_recursively_contained_by.model_id = contains_recursively_parent.source ∧
    contains_recursively_parent.relation.name = "IS_INSTANCE_OF" ∧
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

#guard contains.source.endpoints.any fun pair =>
  pair.source.level == .model_entities &&
    pair.source.allowed_types.contains "Graph" && pair.target.allowed_types.contains "Property"

end Anechoic.RelationModel
