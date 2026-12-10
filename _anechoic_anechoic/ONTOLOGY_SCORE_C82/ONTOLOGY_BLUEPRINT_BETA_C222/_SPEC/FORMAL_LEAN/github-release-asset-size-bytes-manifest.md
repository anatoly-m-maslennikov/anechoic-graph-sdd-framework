## Summary

GitHub Release Asset.Size Bytes Manifest

## Meaning

Size Bytes measures the size of the asset in bytes.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def size_bytes : PropertyManifest where
  property := ⟨"Size Bytes"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
