---
Atom Family: SPEC
Atom ID: AN-S-5511
Concern:
  Subject: Content Artifacts
  Path: Graph/Node//Artifact//SSOT//Realization
  Relation: IS_CONTAINED_BY
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5511@4
  - AN-S-5511@1
  - AN-S-5511@2
  - AN-S-5511@3
State:
  Status: active
  Version: 5
---

## Summary

Content Artifacts Model Declaration

## Meaning

Realization Content Artifacts group Modules, Assets, and Prompts.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_realization_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def content_artifacts : Node where
  ref := ⟨realization.ref.name ++ "/Content Artifacts"⟩
  properties := []
  authority := "SSOT"

def content_artifacts_parent : ModelRelationFact :=
  ⟨content_artifacts.ref.name, is_contained_by, realization.ref.name⟩

end Anechoic.Model
```
