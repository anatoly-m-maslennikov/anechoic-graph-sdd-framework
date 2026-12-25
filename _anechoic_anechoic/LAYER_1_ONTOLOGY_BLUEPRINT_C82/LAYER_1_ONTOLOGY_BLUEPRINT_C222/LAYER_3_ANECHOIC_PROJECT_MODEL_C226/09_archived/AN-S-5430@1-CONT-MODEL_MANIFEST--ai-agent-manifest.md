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
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

AI Agent Manifest

## Meaning

An AI Agent takes part in Project work as an Actor.
Its direct broader type is Actor.

## Formal Manifest

```lean
def ai_agent_parent : ModelRelationFact :=
  ⟨"Actor//AI Agent", is_narrower_than, actor_parent.source⟩
```
