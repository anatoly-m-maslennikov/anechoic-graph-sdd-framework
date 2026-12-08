## Summary

Database Record Manifest

## Meaning

A Database Record represents one stored item.
The Database provides its storage and retrieval.

## Formal Manifest

```lean
def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩
```
