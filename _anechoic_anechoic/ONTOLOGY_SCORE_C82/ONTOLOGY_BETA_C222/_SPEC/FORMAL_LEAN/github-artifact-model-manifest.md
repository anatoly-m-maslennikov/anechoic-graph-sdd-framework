## Summary

GitHub Artifact Model Manifest

## Meaning

GitHub Artifacts represent records owned by GitHub's collaboration and delivery services.

## Formal Manifest

```lean
def github_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//GitHub Artifact"⟩
  properties := []
  authority := "SSOT"

def github_artifact_parent : ModelRelationFact :=
  ⟨github_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
