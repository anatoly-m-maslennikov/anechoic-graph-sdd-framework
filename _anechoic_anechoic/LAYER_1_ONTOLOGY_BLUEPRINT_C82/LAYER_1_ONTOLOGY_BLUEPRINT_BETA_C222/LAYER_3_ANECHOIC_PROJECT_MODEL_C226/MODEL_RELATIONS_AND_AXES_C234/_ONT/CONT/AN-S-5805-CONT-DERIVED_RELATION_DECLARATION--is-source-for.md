---
Atom Family: SPEC
Atom ID: AN-S-5805
Concern:
  Subject: is_source_for
  Path: Graph/Relation///is_derived_from
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5805@4
  - AN-S-5805@1
  - AN-S-5805@2
  - AN-S-5805@3
State:
  Status: active
  Version: 5
---

## Summary

is_source_for

## Meaning

`is_derived_from <--> is_source_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_is_derived_from
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_source_for := counterpart_relation "is_source_for" is_derived_from

end Anechoic.RelationModel
```
