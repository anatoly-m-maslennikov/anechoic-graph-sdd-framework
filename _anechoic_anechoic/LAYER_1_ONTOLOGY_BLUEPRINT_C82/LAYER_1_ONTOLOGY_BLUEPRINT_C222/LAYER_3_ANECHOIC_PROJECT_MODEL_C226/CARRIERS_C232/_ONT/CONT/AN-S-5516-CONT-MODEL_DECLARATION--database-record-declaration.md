---
Atom Family: SPEC
Atom ID: AN-S-5516
Concern:
  Subject: Database Record
  Path: Carrier/Database
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5516@4
  - AN-S-5516@1
  - AN-S-5516@2
  - AN-S-5516@3
State:
  Status: active
  Version: 5
---

## Summary

Database Record Declaration

## Meaning

A Database Record represents one stored item.
The Database provides its storage and retrieval.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_database_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩

end Anechoic.Model
```
