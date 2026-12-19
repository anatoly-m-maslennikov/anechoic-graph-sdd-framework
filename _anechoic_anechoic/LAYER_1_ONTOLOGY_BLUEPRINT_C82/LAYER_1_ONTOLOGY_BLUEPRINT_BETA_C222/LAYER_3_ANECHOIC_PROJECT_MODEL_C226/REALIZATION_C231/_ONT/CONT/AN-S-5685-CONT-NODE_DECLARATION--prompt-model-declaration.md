---
Atom Family: SPEC
Atom ID: AN-S-5685
Concern:
  Subject: Prompt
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
  - AN-S-5685@4
  - AN-S-5685@1
  - AN-S-5685@2
  - AN-S-5685@3
State:
  Status: active
  Version: 5
---

## Summary

Prompt Model Declaration

## Meaning

A Prompt provides instructions consumed by an agent.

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

def prompt : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Prompt"⟩
  properties := []
  authority := "SSOT"

def prompt_parent : ModelRelationFact :=
  ⟨prompt.ref.name, is_contained_by, content_artifacts.ref.name⟩

end Anechoic.Model
```
