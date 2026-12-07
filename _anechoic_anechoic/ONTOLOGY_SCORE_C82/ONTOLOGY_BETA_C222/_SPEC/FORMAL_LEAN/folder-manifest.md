# Folder Manifest

## Meaning

A Folder groups entries in a Filesystem.
It gives those entries a common path.

## Formal Manifest

```lean
def folder_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/Folder", is_contained_by, "Carrier/Filesystem"⟩
```

## Formal Validation

```lean
theorem folder_parent_is_direct :
    (folder_parent.relation.name, folder_parent.target) =
    (is_contained_by.name, filesystem_parent.source) := rfl
```
