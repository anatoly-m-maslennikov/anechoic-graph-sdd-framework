---
Atom Family: SPEC
Atom ID: AN-S-5428
Concern:
  Subject: Agentic Module
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5428@4
  - AN-S-5428@1
  - AN-S-5428@2
  - AN-S-5428@3
State:
  Status: active
  Version: 5
---

## Summary

Agentic Module Model Declaration

## Meaning

An Agentic Module belongs to an Agentic Package. Its file carries executable code, or the Package has zero executable files.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_module_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def agentic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Agentic Module"⟩
  properties := []
  authority := "SSOT"

def agentic_module_parent : ModelRelationFact :=
  ⟨agentic_module.ref.name, is_narrower_than, module_node.ref.name⟩

end Anechoic.Model
```
