---
Atom Family: SPEC
Atom ID: AN-S-5662
Concern:
  Subject: Module
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts
  Relation: IS_CONTAINED_BY
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5662@4
  - AN-S-5662@1
  - AN-S-5662@2
  - AN-S-5662@3
State:
  Status: active
  Version: 5
---

## Summary

Module Model Declaration

## Meaning

A Module is one implementation source file.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_content_artifacts_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def module_node : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Module"⟩
  properties := ["Language"]
  authority := "SSOT"

def module_parent : ModelRelationFact :=
  ⟨module_node.ref.name, is_contained_by, content_artifacts.ref.name⟩

end Anechoic.Model
```
