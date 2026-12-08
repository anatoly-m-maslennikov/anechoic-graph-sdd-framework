## Summary

Database Manifest

## Meaning

A Database stores Database Records.
It gives those records a queryable representation.

## Formal Manifest

```lean
def database_parent : ModelRelationFact :=
  ⟨"Carrier/Database", is_contained_by, "Carrier"⟩
```
