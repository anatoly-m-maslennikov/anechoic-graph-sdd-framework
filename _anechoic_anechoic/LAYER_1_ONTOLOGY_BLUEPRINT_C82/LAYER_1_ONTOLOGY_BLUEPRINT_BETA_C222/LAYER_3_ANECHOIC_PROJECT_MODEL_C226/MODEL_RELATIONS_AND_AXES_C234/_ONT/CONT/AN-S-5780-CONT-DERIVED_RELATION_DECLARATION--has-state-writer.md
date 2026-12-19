---
Atom Family: SPEC
Atom ID: AN-S-5780
Concern:
  Subject: has_state_writer
  Path: Graph/Relation///writes_state_owned_by
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5780@4
  - AN-S-5780@1
  - AN-S-5780@2
  - AN-S-5780@3
State:
  Status: active
  Version: 5
---

## Summary

has_state_writer

## Meaning

`writes_state_owned_by <--> has_state_writer` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_writes_state_owned_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_state_writer := counterpart_relation "has_state_writer" writes_state_owned_by

end Anechoic.RelationModel
```
