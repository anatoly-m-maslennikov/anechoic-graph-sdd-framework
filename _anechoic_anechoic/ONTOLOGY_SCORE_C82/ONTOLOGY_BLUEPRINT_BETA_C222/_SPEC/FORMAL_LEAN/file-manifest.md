## Summary

File Manifest

## Meaning

A File is an addressable unit of content in a Filesystem.
A File can carry the content of an Atom revision.

## Formal Manifest

```lean
def file_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/File", is_contained_by, "Carrier/Filesystem"⟩
```
