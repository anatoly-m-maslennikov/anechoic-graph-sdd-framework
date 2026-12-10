## Summary

Git Repository Model Manifest

## Meaning

A Git Repository has its own object and ref storage. Its location identifies a local repository or remote.

## Formal Manifest

```lean
def git_repository : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Repository"⟩
  properties := ["Location"]
  authority := "SSOT"

def git_repository_parent : ModelRelationFact :=
  ⟨git_repository.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
