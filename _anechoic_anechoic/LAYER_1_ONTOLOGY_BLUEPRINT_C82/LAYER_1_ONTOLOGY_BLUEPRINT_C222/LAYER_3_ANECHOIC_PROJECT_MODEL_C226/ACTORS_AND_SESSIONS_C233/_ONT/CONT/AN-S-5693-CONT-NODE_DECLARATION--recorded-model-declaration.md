---
Atom Family: SPEC
Atom ID: AN-S-5693
Concern:
  Subject: Recorded
  Path: Graph/Node//Artifact//SSOT
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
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

Recorded Model Declaration

## Meaning

A Recorded Artifact represents an observed occurrence.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.node_declaration_ssot_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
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
