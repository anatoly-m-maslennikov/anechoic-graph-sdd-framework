## Summary

GitHub Release Asset.Release ID Manifest

## Meaning

Release ID identifies the Release that owns the asset.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def release_id : PropertyManifest where
  property := ⟨"Release ID"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
