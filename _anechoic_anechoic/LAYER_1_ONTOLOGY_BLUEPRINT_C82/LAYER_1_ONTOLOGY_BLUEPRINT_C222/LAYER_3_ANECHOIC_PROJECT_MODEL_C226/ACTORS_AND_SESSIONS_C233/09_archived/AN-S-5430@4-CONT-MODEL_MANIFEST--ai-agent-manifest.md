---
Atom Family: SPEC
Atom ID: AN-S-5430
Concern:
  Subject: AI Agent
  Path: Actor
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5430@1
  - AN-S-5430@2
  - AN-S-5430@3
State:
  Status: archived
  Version: 4
---

## Summary

AI Agent Manifest

## Meaning

An AI Agent takes part in Project work as an Actor.
Its direct broader type is Actor.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5427
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
def ai_agent_parent : ModelRelationFact :=
  ⟨"Actor//AI Agent", is_narrower_than, actor_parent.source⟩
```
