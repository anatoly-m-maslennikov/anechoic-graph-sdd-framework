---
Atom Family: SPEC
Atom ID: AN-S-5791
Concern:
  Subject: is_downstream_layer_for
  Path: Graph/Relation///is_upstream_layer_for
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5791@4
  - AN-S-5791@1
  - AN-S-5791@2
  - AN-S-5791@3
State:
  Status: active
  Version: 5
---

## Summary

is_downstream_layer_for

## Meaning

`is_upstream_layer_for <--> is_downstream_layer_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_is_upstream_layer_for
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_downstream_layer_for := counterpart_relation "is_downstream_layer_for" is_upstream_layer_for

end Anechoic.RelationModel
```
