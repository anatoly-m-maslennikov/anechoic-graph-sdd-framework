---
Atom Family: SPEC
Atom ID: AN-S-5792
Concern:
  Subject: is_imported_by
  Path: Graph/Relation///imports
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5792@4
  - AN-S-5792@1
  - AN-S-5792@2
  - AN-S-5792@3
State:
  Status: active
  Version: 5
---

## Summary

is_imported_by

## Meaning

`imports <--> is_imported_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_declaration_imports
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def is_imported_by := counterpart_relation "is_imported_by" imports

end Anechoic.RelationModel
```
