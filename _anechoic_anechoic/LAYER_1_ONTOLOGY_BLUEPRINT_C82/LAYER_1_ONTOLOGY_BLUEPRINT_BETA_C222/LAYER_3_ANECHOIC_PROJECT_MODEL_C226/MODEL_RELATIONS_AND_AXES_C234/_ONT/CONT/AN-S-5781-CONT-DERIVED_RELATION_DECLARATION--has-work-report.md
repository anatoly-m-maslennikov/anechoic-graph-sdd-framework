---
Atom Family: SPEC
Atom ID: AN-S-5781
Concern:
  Subject: has_work_report
  Path: Graph/Relation///IS_WORK_REPORT_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5781@4
  - AN-S-5781@1
  - AN-S-5781@2
  - AN-S-5781@3
State:
  Status: active
  Version: 5
---

## Summary

has_work_report

## Meaning

`IS_WORK_REPORT_FOR <--> has_work_report` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_work_report_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_work_report := counterpart_relation "has_work_report" is_work_report_for

end Anechoic.RelationModel
```
