## Summary

Ephemeral Model Manifest

## Meaning

An Ephemeral Node represents state held for ongoing work.

## Formal Manifest

```lean
def ephemeral : Node where
  ref := ⟨node_parent.source ++ "//Ephemeral"⟩
  properties := []
  authority := "SSOT"

def ephemeral_parent : ModelRelationFact :=
  ⟨ephemeral.ref.name, is_narrower_than, node_parent.source⟩
```
