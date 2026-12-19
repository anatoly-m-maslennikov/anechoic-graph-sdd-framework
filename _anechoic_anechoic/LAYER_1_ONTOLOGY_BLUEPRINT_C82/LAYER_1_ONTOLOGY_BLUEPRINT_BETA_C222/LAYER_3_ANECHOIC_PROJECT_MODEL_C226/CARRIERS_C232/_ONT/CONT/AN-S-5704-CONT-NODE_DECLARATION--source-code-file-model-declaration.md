---
Atom Family: SPEC
Atom ID: AN-S-5704
Concern:
  Subject: Source Code File
  Path: Carrier/Filesystem/File//Executable File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5704@4
  - AN-S-5704@1
  - AN-S-5704@2
  - AN-S-5704@3
State:
  Status: active
  Version: 5
---

## Summary

Source Code File Model Declaration

## Meaning

A Source Code File carries code for an interpreter or compiler. Rust source uses this type.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_executable_file_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def source_code_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Source Code File"⟩
  properties := []
  authority := "SSOT"

def source_code_file_parent : ModelRelationFact :=
  ⟨source_code_file.ref.name, is_narrower_than, executable_file.ref.name⟩

end Anechoic.Model
```
