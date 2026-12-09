## Summary

Git Index Model Manifest

## Meaning

A Git Index records the paths and staged contents for a Worktree.

## Formal Manifest

```lean
def git_index : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Index"⟩
  properties := ["Repository Location", "Worktree Path", "Entry Paths"]
  authority := "SSOT"

def git_index_parent : ModelRelationFact :=
  ⟨git_index.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
