---
Atom Family: SPEC
Atom ID: AN-S-5527
Concern:
  Subject: Filesystem
  Path: Carrier
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5527@4
  - AN-S-5527@1
  - AN-S-5527@2
  - AN-S-5527@3
State:
  Status: active
  Version: 5
---

## Summary

Filesystem Declaration

## Meaning

A Filesystem organizes Files and Folders at named paths.
It provides path-based storage for Carriers.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_carrier_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def filesystem_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem", is_contained_by, "Carrier"⟩

end Anechoic.Model
```
