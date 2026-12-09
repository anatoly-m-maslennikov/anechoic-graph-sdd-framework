## Summary

GitHub Release Asset Model Manifest

## Meaning

A GitHub Release Asset is a downloadable file attached to a GitHub Release. [GitHub](https://docs.github.com/en/rest/releases/assets)

## Formal Manifest

```lean
def github_release_asset : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release Asset"⟩
  properties := ["ID", "Repository ID", "Release ID", "Name", "Size Bytes", "Download URL"]
  authority := "SSOT"

def github_release_asset_parent : ModelRelationFact :=
  ⟨github_release_asset.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
