---
Atom Family: SPEC
Atom ID: AN-S-5751
Concern:
  Subject: Unit
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5751@4
  - AN-S-5751@1
  - AN-S-5751@2
  - AN-S-5751@3
State:
  Status: active
  Version: 5
---

## Summary

Unit Model Manifest

## Meaning

A Unit is a class, function, or method in a Module.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_module_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def unit : Node where
  ref := ⟨module_node.ref.name ++ "/Unit"⟩
  properties := ["Form"]
  authority := "SSOT"

def unit_parent : ModelRelationFact :=
  ⟨unit.ref.name, is_contained_by, module_node.ref.name⟩

end Anechoic.Model
```
