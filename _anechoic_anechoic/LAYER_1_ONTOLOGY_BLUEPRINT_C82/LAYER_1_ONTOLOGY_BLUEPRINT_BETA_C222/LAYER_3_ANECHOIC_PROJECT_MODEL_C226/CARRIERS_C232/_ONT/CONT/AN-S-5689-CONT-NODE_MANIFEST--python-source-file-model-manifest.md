---
Atom Family: SPEC
Atom ID: AN-S-5689
Concern:
  Subject: Python Source File
  Path: Carrier/Filesystem/File//Executable File//Source Code File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5689@4
  - AN-S-5689@1
  - AN-S-5689@2
  - AN-S-5689@3
State:
  Status: active
  Version: 5
---

## Summary

Python Source File Model Manifest

## Meaning

A Python Source File carries Python source code.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_manifest_source_code_file_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def python_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//Python Source File"⟩
  properties := []
  authority := "SSOT"

def python_source_file_parent : ModelRelationFact :=
  ⟨python_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

end Anechoic.Model
```
