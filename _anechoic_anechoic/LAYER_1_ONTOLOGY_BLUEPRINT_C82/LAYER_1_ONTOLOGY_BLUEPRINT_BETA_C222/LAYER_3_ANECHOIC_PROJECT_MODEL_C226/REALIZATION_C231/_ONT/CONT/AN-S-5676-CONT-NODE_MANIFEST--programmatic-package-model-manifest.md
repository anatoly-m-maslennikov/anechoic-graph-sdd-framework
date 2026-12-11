---
Atom Family: SPEC
Atom ID: AN-S-5676
Concern:
  Subject: Programmatic Package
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
  - AN-S-5676@4
  - AN-S-5676@1
  - AN-S-5676@2
  - AN-S-5676@3
State:
  Status: active
  Version: 5
---

## Summary

Programmatic Package Model Manifest

## Meaning

An unmarked Package with at least one executable file is a Programmatic Package.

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

def programmatic_package : Node where
  ref := ⟨package.ref.name ++ "//Programmatic Package"⟩
  properties := []
  authority := "SSOT"

def programmatic_package_parent : ModelRelationFact :=
  ⟨programmatic_package.ref.name, is_narrower_than, package.ref.name⟩

end Anechoic.Model
```
