## Summary

Git Branch Model Manifest

## Meaning

A Git Branch is a named ref in a local or remote repository.

## Formal Manifest

```lean
def git_branch : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Branch"⟩
  properties := ["Repository Location", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_branch_parent : ModelRelationFact :=
  ⟨git_branch.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
