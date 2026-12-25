---
Atom Family: SPEC
Atom ID: AN-S-5774
Concern:
  Subject: has_process_started_by
  Path: Graph/Relation///starts_process_of
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5774@4
  - AN-S-5774@1
  - AN-S-5774@2
  - AN-S-5774@3
State:
  Status: active
  Version: 5
---

## Summary

has_process_started_by

## Meaning

`starts_process_of <--> has_process_started_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_starts_process_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_process_started_by := counterpart_relation "has_process_started_by" starts_process_of

end Anechoic.RelationModel
```
