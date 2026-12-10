## Summary

Git Reflog Model Manifest

## Meaning

A Git Reflog records changes to a ref in a local repository.

## Formal Manifest

```lean
def git_reflog : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Reflog"⟩
  properties := ["Repository Location", "Ref Name", "Worktree Path"]
  authority := "SSOT"

def git_reflog_parent : ModelRelationFact :=
  ⟨git_reflog.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
