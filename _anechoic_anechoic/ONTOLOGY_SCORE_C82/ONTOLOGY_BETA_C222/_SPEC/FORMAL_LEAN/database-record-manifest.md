# Database Record Manifest

## Meaning

A Database Record represents one stored item.
The Database provides its storage and retrieval.

## Formal Manifest

```lean
def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩
```

## Formal Validation

```lean
theorem database_record_parent_is_direct :
    (database_record_parent.relation.name, database_record_parent.target) =
    (is_contained_by.name, database_parent.source) := rfl
```
