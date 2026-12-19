---
Atom Family: SPEC
Atom ID: AN-S-5762
Concern:
  Subject: consumes_events_published_by
  Path: Graph/Relation///publishes_events_consumed_by
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5762@4
  - AN-S-5762@1
  - AN-S-5762@2
  - AN-S-5762@3
State:
  Status: active
  Version: 5
---

## Summary

consumes_events_published_by

## Meaning

`publishes_events_consumed_by <--> consumes_events_published_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_publishes_events_consumed_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def consumes_events_published_by := counterpart_relation "consumes_events_published_by" publishes_events_consumed_by

end Anechoic.RelationModel
```
