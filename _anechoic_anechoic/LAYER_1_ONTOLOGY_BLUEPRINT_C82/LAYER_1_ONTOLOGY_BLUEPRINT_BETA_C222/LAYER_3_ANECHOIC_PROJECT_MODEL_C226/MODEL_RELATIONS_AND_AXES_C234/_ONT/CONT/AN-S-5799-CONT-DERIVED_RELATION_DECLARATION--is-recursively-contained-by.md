---
Atom Family: SPEC
Atom ID: AN-S-5799
Concern:
  Subject: is_recursively_contained_by
  Path: Graph/Relation///contains_recursively
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5799@4
  - AN-S-5799@1
  - AN-S-5799@2
  - AN-S-5799@3
State:
  Status: active
  Version: 5
---

## Summary

is_recursively_contained_by

## Meaning

`contains_recursively <--> is_recursively_contained_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_contains_recursively
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_recursively_contained_by := counterpart_relation "is_recursively_contained_by" contains_recursively

end Anechoic.RelationModel
```
