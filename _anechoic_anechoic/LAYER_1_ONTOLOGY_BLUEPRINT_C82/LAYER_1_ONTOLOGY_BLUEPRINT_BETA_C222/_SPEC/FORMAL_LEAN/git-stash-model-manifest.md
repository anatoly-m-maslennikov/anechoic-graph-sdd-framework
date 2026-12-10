## Summary

Git Stash Model Manifest

## Meaning

A Git Stash identifies a saved working state in a local repository.

## Formal Manifest

```lean
def git_stash : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Stash"⟩
  properties := ["Repository Location", "Selector", "Commit ID", "Message"]
  authority := "SSOT"

def git_stash_parent : ModelRelationFact :=
  ⟨git_stash.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
