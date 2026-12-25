---
Atom Family: SPEC
Atom ID: AN-S-5666
Concern:
  Subject: Operator
  Path: Actor
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5666@4
  - AN-S-5666@1
  - AN-S-5666@2
  - AN-S-5666@3
State:
  Status: active
  Version: 5
---

## Summary

Operator Declaration

## Meaning

An Operator takes part in Project work as a human Actor.
Its direct broader type is Actor.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.model_declaration_actor_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def operator_parent : ModelRelationFact :=
  ⟨"Actor//Operator", is_narrower_than, actor_parent.source⟩

end Anechoic.Model
```
