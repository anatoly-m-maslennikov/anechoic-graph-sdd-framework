## Summary

Git Tag Model Manifest

## Meaning

A Git Tag is a named Git ref. An annotated tag also has a tag object.

## Formal Manifest

```lean
def git_tag : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Tag"⟩
  properties := ["Repository Location", "Ref Name", "Target Object ID", "Tag Object ID"]
  authority := "SSOT"

def git_tag_parent : ModelRelationFact :=
  ⟨git_tag.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
