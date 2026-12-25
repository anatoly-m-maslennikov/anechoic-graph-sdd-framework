---
Atom Family: SPEC
Atom ID: AN-S-5785
Concern:
  Subject: is_axis_value_for
  Path: Graph/Relation///HAS_AXIS_VALUE
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5785@4
  - AN-S-5785@1
  - AN-S-5785@2
  - AN-S-5785@3
State:
  Status: active
  Version: 5
---

## Summary

is_axis_value_for

## Meaning

`HAS_AXIS_VALUE <--> is_axis_value_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_has_axis_value
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_axis_value_for := counterpart_relation "is_axis_value_for" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])

end Anechoic.RelationModel
```
