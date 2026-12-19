---
Atom Family: SPEC
Atom ID: AN-S-5525
Concern:
  Subject: Executable File
  Path: Carrier/Filesystem/File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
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

Executable File Model Declaration

## Meaning

An Executable File carries executable code.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_file_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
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
