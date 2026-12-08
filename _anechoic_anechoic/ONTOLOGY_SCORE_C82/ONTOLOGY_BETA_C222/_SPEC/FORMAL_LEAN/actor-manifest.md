## Summary

Actor Manifest

## Meaning

An Actor participates in Project work.
It describes who takes part.

## Formal Manifest

```lean
def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩
```
