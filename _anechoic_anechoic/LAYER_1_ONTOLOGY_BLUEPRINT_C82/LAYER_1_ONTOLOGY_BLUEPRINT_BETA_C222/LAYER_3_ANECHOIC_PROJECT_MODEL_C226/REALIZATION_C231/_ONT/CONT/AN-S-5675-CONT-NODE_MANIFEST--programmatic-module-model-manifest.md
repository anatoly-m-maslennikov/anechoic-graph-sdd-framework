---
Atom Family: SPEC
Atom ID: AN-S-5675
Concern:
  Subject: Programmatic Module
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5675@4
  - AN-S-5675@1
  - AN-S-5675@2
  - AN-S-5675@3
State:
  Status: active
  Version: 5
---

## Summary

Programmatic Module Model Manifest

## Meaning

A Programmatic Module carries executable code in an ordinary Package.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_module_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def programmatic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Programmatic Module"⟩
  properties := []
  authority := "SSOT"

def programmatic_module_parent : ModelRelationFact :=
  ⟨programmatic_module.ref.name, is_narrower_than, module_node.ref.name⟩

end Anechoic.Model
```
