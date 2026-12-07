# Filesystem Manifest

## Meaning

A Filesystem organizes Files and Folders at named paths.
It provides path-based storage for Carriers.

## Formal Manifest

```lean
def filesystem_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem", is_contained_by, "Carrier"⟩
```

## Formal Validation

```lean
theorem filesystem_parent_is_direct :
    (filesystem_parent.relation.name, filesystem_parent.target) =
    (is_contained_by.name, carrier_parent.source) := rfl
```
