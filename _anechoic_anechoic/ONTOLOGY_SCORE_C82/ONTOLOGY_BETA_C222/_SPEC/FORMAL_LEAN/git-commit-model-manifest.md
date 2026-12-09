## Summary

Git Commit Model Manifest

## Meaning

A Git Commit has one object identity across copies of the same object.

## Formal Manifest

```lean
def git_commit : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Commit"⟩
  properties := ["Object ID", "Tree ID", "Parent IDs", "Author", "Committer", "Authored At", "Committed At", "Message"]
  authority := "SSOT"

def git_commit_parent : ModelRelationFact :=
  ⟨git_commit.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
