---
Atom Family: SPEC
Atom ID: AN-S-5796
Concern:
  Subject: is_parent_of
  Path: Graph/Relation///IS_CHILD_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5796@4
  - AN-S-5796@1
  - AN-S-5796@2
  - AN-S-5796@3
State:
  Status: active
  Version: 5
---

## Summary

is_parent_of

## Meaning

`IS_CHILD_OF <--> is_parent_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_child_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_parent_of := counterpart_relation "is_parent_of" is_child_of

end Anechoic.RelationModel
```
