---
Atom Family: SPEC
Atom ID: AN-S-5430
Concern:
  Subject: AI Agent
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
  - AN-S-5430@4
  - AN-S-5430@1
  - AN-S-5430@2
  - AN-S-5430@3
State:
  Status: active
  Version: 5
---

## Summary

AI Agent Declaration

## Meaning

An AI Agent takes part in Project work as an Actor.
Its direct broader type is Actor.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.model_declaration_actor_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ai_agent_parent : ModelRelationFact :=
  ⟨"Actor//AI Agent", is_narrower_than, actor_parent.source⟩

end Anechoic.Model
```
