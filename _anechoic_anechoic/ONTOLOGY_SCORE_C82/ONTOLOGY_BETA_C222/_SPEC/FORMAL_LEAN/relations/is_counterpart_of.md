## Summary

IS_COUNTERPART_OF

## Meaning

Declare a Relation's counterpart once, from the Derived Relation.
Write `x <--> y` for `y IS_COUNTERPART_OF x`. The original can be SSOT or Derived.

## Formal Manifest

```lean
def is_counterpart_of : Relation where
  name := "IS_COUNTERPART_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Derived Relation"] }
      target := { level := .model_entities, allowed_types := ["Relation"] } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<-->", .target_then_source⟩]
```
