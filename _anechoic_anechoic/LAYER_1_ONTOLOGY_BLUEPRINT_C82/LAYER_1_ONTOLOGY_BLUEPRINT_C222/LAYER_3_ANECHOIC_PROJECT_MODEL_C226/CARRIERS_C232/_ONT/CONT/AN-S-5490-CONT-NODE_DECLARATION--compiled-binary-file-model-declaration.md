---
Atom Family: SPEC
Atom ID: AN-S-5490
Concern:
  Subject: Compiled Binary File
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
  - AN-S-5490@4
  - AN-S-5490@1
  - AN-S-5490@2
  - AN-S-5490@3
State:
  Status: active
  Version: 5
---

## Summary

Compiled Binary File Model Declaration

## Meaning

A Compiled Binary File carries compiled code for execution, loading, or linking. A Rust build can produce this type.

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

def compiled_binary_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Compiled Binary File"⟩
  properties := []
  authority := "SSOT"

def compiled_binary_file_parent : ModelRelationFact :=
  ⟨compiled_binary_file.ref.name, is_narrower_than, executable_file.ref.name⟩

end Anechoic.Model
```
