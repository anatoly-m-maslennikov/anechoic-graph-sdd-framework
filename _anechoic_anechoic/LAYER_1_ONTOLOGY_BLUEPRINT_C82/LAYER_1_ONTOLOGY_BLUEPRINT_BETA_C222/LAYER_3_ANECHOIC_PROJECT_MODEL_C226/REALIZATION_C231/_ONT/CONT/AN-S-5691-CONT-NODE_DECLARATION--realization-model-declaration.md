---
Atom Family: SPEC
Atom ID: AN-S-5691
Concern:
  Subject: Realization
  Path: Graph/Node//Artifact//SSOT
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5691@4
  - AN-S-5691@1
  - AN-S-5691@2
  - AN-S-5691@3
State:
  Status: active
  Version: 5
---

## Summary

Realization Model Declaration

## Meaning

A Realization describes the implemented system.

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

def realization : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Realization"⟩
  properties := []
  authority := "SSOT"

def realization_parent : ModelRelationFact :=
  ⟨realization.ref.name, is_narrower_than, ssot_artifact.ref.name⟩

end Anechoic.Model
```
