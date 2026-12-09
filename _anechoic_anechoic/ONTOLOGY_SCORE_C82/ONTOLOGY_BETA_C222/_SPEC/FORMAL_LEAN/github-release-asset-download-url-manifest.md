## Summary

GitHub Release Asset.Download URL Manifest

## Meaning

Download URL is the asset's reported download address.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def download_url : PropertyManifest where
  property := ⟨"Download URL"⟩
  subject := .owned (.node github_release_asset.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
