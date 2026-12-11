---
Atom Family: SPEC
Atom ID: AN-S-5784
Concern:
  Subject: is_applied_by
  Path: Graph/Relation///APPLIES
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5784@4
  - AN-S-5784@1
  - AN-S-5784@2
  - AN-S-5784@3
State:
  Status: active
  Version: 5
---

## Summary

is_applied_by

## Meaning

`APPLIES <--> is_applied_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_applies
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_applied_by := counterpart_relation "is_applied_by" applies

end Anechoic.RelationModel
```
