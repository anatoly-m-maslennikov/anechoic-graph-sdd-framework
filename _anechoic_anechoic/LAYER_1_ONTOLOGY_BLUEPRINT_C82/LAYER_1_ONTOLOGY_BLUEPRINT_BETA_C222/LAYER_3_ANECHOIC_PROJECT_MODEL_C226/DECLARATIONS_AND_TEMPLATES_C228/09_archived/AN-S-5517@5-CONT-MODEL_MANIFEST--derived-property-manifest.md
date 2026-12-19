---
Atom Family: SPEC
Atom ID: AN-S-5517
Concern:
  Subject: Derived Property Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Model
    Manifest//Entity Manifest//Property Pattern Manifest//Property Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5517@4
  - AN-S-5517@1
  - AN-S-5517@2
  - AN-S-5517@3
State:
  Status: archived
  Version: 5
---

## Summary

Derived Property Manifest

## Meaning

A Derived Property Manifest declares a Property whose value authority is Derived.
The Property declaration supplies its direct owner, format, and cardinalities.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def derived_property_manifest_parent : ModelRelationFact :=
  ⟨property_manifest_template_parent.source ++ "//Derived Property Manifest", is_narrower_than,
    property_manifest_template_parent.source⟩

def property_manifest_template_id (property : PropertyManifest) : String :=
  if property.value.authority == some "Derived" then "derived_property_manifest"
  else "property_manifest"

end Anechoic.Model
```
