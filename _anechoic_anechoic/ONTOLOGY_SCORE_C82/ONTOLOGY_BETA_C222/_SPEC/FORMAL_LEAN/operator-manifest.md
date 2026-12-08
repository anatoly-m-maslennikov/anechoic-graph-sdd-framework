## Summary

Operator Manifest

## Meaning

An Operator takes part in Project work as a human Actor.
Its direct broader type is Actor.

## Formal Manifest

```lean
def operator_parent : ModelRelationFact :=
  ⟨"Actor//Operator", is_narrower_than, actor_parent.source⟩
```
