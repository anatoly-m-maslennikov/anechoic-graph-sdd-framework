---
Atom Family: SPEC
Atom ID: AN-S-5798
Concern:
  Subject: is_realization_of
  Path: Graph/Relation///HAS_REALIZATION
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5798@4
  - AN-S-5798@1
  - AN-S-5798@2
  - AN-S-5798@3
State:
  Status: active
  Version: 5
---

## Summary

is_realization_of

## Meaning

`HAS_REALIZATION <--> is_realization_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_has_realization
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_realization_of := counterpart_relation "is_realization_of" has_realization

end Anechoic.RelationModel
```
