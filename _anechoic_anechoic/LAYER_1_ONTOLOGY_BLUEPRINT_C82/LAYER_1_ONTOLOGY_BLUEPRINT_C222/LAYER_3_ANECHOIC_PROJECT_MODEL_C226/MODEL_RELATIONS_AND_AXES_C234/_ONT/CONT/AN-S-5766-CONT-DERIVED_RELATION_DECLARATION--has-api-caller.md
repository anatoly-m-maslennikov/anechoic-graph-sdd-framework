---
Atom Family: SPEC
Atom ID: AN-S-5766
Concern:
  Subject: has_api_caller
  Path: Graph/Relation///calls_api_of
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5766@4
  - AN-S-5766@1
  - AN-S-5766@2
  - AN-S-5766@3
State:
  Status: active
  Version: 5
---

## Summary

has_api_caller

## Meaning

`calls_api_of <--> has_api_caller` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_calls_api_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_api_caller := counterpart_relation "has_api_caller" calls_api_of

end Anechoic.RelationModel
```
