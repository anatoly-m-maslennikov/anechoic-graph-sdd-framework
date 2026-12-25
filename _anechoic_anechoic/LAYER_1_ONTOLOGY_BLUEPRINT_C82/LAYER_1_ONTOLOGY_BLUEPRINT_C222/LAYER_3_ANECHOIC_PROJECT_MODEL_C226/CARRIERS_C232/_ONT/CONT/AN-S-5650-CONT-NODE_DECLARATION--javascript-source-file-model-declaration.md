---
Atom Family: SPEC
Atom ID: AN-S-5650
Concern:
  Subject: JavaScript Source File
  Path: Carrier/Filesystem/File//Executable File//Source Code File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5650@4
  - AN-S-5650@1
  - AN-S-5650@2
  - AN-S-5650@3
State:
  Status: active
  Version: 5
---

## Summary

JavaScript Source File Model Declaration

## Meaning

A JavaScript Source File carries JavaScript source code.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.node_declaration_source_code_file_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def javascript_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//JavaScript Source File"⟩
  properties := []
  authority := "SSOT"

def javascript_source_file_parent : ModelRelationFact :=
  ⟨javascript_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩

end Anechoic.Model
```
