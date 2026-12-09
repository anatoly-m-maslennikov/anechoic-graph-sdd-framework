## Summary

Git Worktree Model Manifest

## Meaning

A Git Worktree is a checked-out working tree associated with a local repository.

## Formal Manifest

```lean
def git_worktree : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Worktree"⟩
  properties := ["Repository Location", "Path", "Head Ref", "Head Commit ID"]
  authority := "SSOT"

def git_worktree_parent : ModelRelationFact :=
  ⟨git_worktree.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
