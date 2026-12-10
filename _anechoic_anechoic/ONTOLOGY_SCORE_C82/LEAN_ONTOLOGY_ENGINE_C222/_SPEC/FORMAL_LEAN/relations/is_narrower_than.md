## Summary

IS_NARROWER_THAN

## Meaning

Relate a narrower Model kind to its broader kind.
The narrower kind inherits applicable Property and Relation constraints.

## Formal Manifest

```lean
def is_narrower_than : Relation where
  name := "IS_NARROWER_THAN"
  endpoints := [
    { source := { level := .model_entities }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  acyclic := true
  short_notations := [⟨.canonical, "<//", .source_then_target⟩]

def is_narrower_than_parent : ModelRelationFact :=
  relation_instance_parent is_narrower_than
```
