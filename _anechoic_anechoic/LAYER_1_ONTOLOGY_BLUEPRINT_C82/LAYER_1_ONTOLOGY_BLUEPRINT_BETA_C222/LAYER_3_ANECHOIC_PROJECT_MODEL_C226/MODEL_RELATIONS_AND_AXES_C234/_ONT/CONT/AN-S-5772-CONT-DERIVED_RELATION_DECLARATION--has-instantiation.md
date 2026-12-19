---
Atom Family: SPEC
Atom ID: AN-S-5772
Concern:
  Subject: has_instantiation
  Path: Graph/Relation///IS_INSTANTIATION_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5772@4
  - AN-S-5772@1
  - AN-S-5772@2
  - AN-S-5772@3
State:
  Status: active
  Version: 5
---

## Summary

has_instantiation

## Meaning

`IS_INSTANTIATION_OF <--> has_instantiation` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def has_instantiation := counterpart_relation "has_instantiation" is_instantiation_of
  (short_notations := [⟨.canonical, "///", .source_then_target⟩])

end Anechoic.RelationModel
```
