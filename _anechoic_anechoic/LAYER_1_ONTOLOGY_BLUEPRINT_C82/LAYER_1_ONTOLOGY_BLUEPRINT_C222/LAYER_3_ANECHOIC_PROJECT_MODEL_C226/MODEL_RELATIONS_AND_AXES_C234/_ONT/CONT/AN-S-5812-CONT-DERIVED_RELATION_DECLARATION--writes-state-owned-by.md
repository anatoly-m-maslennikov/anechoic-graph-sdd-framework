---
Atom Family: SPEC
Atom ID: AN-S-5812
Concern:
  Subject: writes_state_owned_by
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5812@5
  - AN-S-5812@4
  - AN-S-5812@1
  - AN-S-5812@2
  - AN-S-5812@3
State:
  Status: active
  Version: 6
---

## Summary

writes_state_owned_by

## Meaning

Relate a writing Package to the Package that owns the resource.
Derive the edge from a resolved write of that resource.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_package_model_address_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def writes_state_owned_by : Relation where
  name := "writes_state_owned_by"
  endpoints := [
    { source := { level := .instances, allowed_types := [package_model_address] }
      target := { level := .instances, allowed_types := [package_model_address] } }
  ]
  definition := .from_evidence "AN-S-4874"

def writes_state_owned_by_parent : ModelRelationFact :=
  relation_model_parent writes_state_owned_by

end Anechoic.RelationModel
```
