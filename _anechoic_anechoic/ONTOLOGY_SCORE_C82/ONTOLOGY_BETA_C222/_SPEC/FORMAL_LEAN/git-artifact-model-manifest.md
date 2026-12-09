## Summary

Git Artifact Model Manifest

## Meaning

Git Artifacts represent repository history, named refs, or local working state. [Git data model](https://git-scm.com/docs/gitdatamodel)

## Formal Manifest

```lean
def git_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//Git Artifact"⟩
  properties := []
  authority := "SSOT"

def git_artifact_parent : ModelRelationFact :=
  ⟨git_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
