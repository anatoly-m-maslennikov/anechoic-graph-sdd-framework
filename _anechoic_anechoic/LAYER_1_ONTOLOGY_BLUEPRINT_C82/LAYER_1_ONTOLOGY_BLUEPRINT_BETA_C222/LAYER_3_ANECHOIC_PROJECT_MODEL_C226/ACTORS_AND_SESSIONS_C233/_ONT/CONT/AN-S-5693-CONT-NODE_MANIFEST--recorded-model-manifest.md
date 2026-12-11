---
Atom Family: SPEC
Atom ID: AN-S-5693
Concern:
  Subject: Recorded
  Path: Graph/Node//Artifact//SSOT
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5693@4
  - AN-S-5693@1
  - AN-S-5693@2
  - AN-S-5693@3
State:
  Status: active
  Version: 5
---

## Summary

Recorded Model Manifest

## Meaning

A Recorded Artifact represents an observed occurrence.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.node_manifest_ssot_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def recorded : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Recorded"⟩
  properties := []
  authority := "SSOT"

def recorded_parent : ModelRelationFact :=
  ⟨recorded.ref.name, is_narrower_than, ssot_artifact.ref.name⟩

end Anechoic.Model
```
