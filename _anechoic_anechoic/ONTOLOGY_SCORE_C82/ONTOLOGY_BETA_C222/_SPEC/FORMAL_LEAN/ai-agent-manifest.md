# AI Agent Manifest

## Meaning

An AI Agent takes part in Project work as an Actor.
Its direct broader type is Actor.

## Formal Manifest

```lean
def ai_agent_parent : ModelRelationFact :=
  ⟨"Actor//AI Agent", is_narrower_than, actor_parent.source⟩
```

## Formal Validation

```lean
theorem ai_agent_parent_is_direct :
    (ai_agent_parent.relation.name, ai_agent_parent.target) =
    (is_narrower_than.name, actor_parent.source) := rfl
```
