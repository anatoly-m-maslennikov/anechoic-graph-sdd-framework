---
Atom Family: SPEC
Atom ID: AN-S-5778
Concern:
  Subject: has_ssot_carrier
  Path: Graph/Relation///CARRIES_SSOT_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5778@4
  - AN-S-5778@1
  - AN-S-5778@2
  - AN-S-5778@3
State:
  Status: active
  Version: 5
---

## Summary

has_ssot_carrier

## Meaning

`CARRIES_SSOT_FOR <--> has_ssot_carrier` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_carries_ssot_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_ssot_carrier := counterpart_relation "has_ssot_carrier" carries_ssot_for

end Anechoic.RelationModel
```
