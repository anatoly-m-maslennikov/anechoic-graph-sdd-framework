# Database Manifest

## Meaning

A Database stores Database Records.
It gives those records a queryable representation.

## Formal Manifest

```lean
def database_parent : ModelRelationFact :=
  ⟨"Carrier/Database", is_contained_by, "Carrier"⟩
```

## Formal Validation

```lean
theorem database_parent_is_direct :
    (database_parent.relation.name, database_parent.target) =
    (is_contained_by.name, carrier_parent.source) := rfl
```
