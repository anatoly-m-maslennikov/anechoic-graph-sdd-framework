---
Atom Family: SPEC
Atom ID: AN-S-5727
Concern:
  Subject: Tests Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5727@4
  - AN-S-5727@1
  - AN-S-5727@2
  - AN-S-5727@3
State:
  Status: active
  Version: 5
---

## Summary

Tests Package Model Manifest

## Meaning

The `__tests` folder suffix marks a Tests Package and its descendants.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_package_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def tests_package : Node where
  ref := ⟨package.ref.name ++ "//Tests Package"⟩
  properties := []
  authority := "SSOT"

def tests_package_parent : ModelRelationFact :=
  ⟨tests_package.ref.name, is_narrower_than, package.ref.name⟩

end Anechoic.Model
```
