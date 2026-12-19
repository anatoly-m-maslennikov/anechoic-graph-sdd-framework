---
Atom Family: SPEC
Atom ID: AN-S-5763
Concern:
  Subject: contains
  Path: Graph/Relation///IS_CONTAINED_BY
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5763@4
  - AN-S-5763@1
  - AN-S-5763@2
  - AN-S-5763@3
State:
  Status: active
  Version: 5
---

## Summary

contains

## Meaning

`IS_CONTAINED_BY <--> contains` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def contains := counterpart_relation "contains" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])

end Anechoic.RelationModel
```
