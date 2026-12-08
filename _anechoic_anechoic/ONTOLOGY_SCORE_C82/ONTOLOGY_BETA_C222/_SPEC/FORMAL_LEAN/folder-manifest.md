## Summary

Folder Manifest

## Meaning

A Folder groups entries in a Filesystem.
It gives those entries a common path.

## Formal Manifest

```lean
def folder_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/Folder", is_contained_by, "Carrier/Filesystem"⟩
```
