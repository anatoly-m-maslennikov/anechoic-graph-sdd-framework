---
Atom Family: SPEC
Atom ID: AN-S-5515
Concern:
  Subject: Database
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
  - AN-S-5515@4
  - AN-S-5515@1
  - AN-S-5515@2
  - AN-S-5515@3
State:
  Status: active
  Version: 5
---

## Summary

Database Declaration

## Meaning

A Database stores Database Records.
It gives those records a queryable representation.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_carrier_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def database_parent : ModelRelationFact :=
  ⟨"Carrier/Database", is_contained_by, "Carrier"⟩

end Anechoic.Model
```
