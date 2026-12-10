## Summary

GitHub Release Model Manifest

## Meaning

A GitHub Release describes a publication based on a Git tag. [GitHub](https://docs.github.com/en/rest/releases/releases)

## Formal Manifest

```lean
def github_release : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release"⟩
  properties := ["ID", "Repository ID", "Tag Name", "Title", "Draft", "Prerelease", "Published At"]
  authority := "SSOT"

def github_release_parent : ModelRelationFact :=
  ⟨github_release.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
