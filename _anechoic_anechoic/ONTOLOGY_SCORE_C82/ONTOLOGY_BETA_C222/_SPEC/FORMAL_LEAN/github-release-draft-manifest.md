## Summary

GitHub Release.Draft Manifest

## Meaning

Draft records whether the item is a draft.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def draft : PropertyManifest where
  property := ⟨"Draft"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Title"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
