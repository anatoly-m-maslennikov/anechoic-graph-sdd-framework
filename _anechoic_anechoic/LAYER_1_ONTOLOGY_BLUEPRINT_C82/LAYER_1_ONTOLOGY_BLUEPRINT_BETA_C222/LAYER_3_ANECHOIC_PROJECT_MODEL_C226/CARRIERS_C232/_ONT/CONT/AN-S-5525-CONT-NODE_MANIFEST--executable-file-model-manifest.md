---
Atom Family: SPEC
Atom ID: AN-S-5525
Concern:
  Subject: Executable File
  Path: Carrier/Filesystem/File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5525@4
  - AN-S-5525@1
  - AN-S-5525@2
  - AN-S-5525@3
State:
  Status: active
  Version: 5
---

## Summary

Executable File Model Manifest

## Meaning

An Executable File carries executable code.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_manifest_file_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def executable_file : Node where
  ref := ⟨file_parent.source ++ "//Executable File"⟩
  properties := []
  authority := "SSOT"

def executable_file_parent : ModelRelationFact :=
  ⟨executable_file.ref.name, is_narrower_than, file_parent.source⟩

end Anechoic.Model
```
