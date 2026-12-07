# File Manifest

## Meaning

A File is an addressable unit of content in a Filesystem.
A File can carry the content of an Atom revision.

## Formal Manifest

```lean
def file_parent : ModelRelationFact :=
  ⟨"Carrier/Filesystem/File", is_contained_by, "Carrier/Filesystem"⟩
```

## Formal Validation

```lean
theorem file_parent_is_direct :
    (file_parent.relation.name, file_parent.target) =
    (is_contained_by.name, filesystem_parent.source) := rfl
```
