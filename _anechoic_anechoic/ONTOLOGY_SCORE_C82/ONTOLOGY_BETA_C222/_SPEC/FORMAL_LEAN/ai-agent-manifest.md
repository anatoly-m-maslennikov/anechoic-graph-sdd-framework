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
