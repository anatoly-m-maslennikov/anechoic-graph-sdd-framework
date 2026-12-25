---
Atom Family: SPEC
Atom ID: AN-S-5777
Concern:
  Subject: has_solution
  Path: Graph/Relation///IS_SOLUTION_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5777@4
  - AN-S-5777@1
  - AN-S-5777@2
  - AN-S-5777@3
State:
  Status: active
  Version: 5
---

## Summary

has_solution

## Meaning

`IS_SOLUTION_FOR <--> has_solution` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_solution_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_solution := counterpart_relation "has_solution" is_solution_for

end Anechoic.RelationModel
```
