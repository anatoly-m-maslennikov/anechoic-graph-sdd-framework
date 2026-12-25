---
Atom Family: SPEC
Atom ID: AN-S-5759
Concern:
  Subject: blocks
  Path: Graph/Relation///IS_BLOCKED_BY
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5759@4
  - AN-S-5759@1
  - AN-S-5759@2
  - AN-S-5759@3
State:
  Status: active
  Version: 5
---

## Summary

blocks

## Meaning

`IS_BLOCKED_BY <--> blocks` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_blocked_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def blocks := counterpart_relation "blocks" is_blocked_by

end Anechoic.RelationModel
```
