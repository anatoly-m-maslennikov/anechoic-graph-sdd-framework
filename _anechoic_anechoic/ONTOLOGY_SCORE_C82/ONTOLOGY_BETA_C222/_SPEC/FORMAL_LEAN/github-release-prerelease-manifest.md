## Summary

GitHub Release.Prerelease Manifest

## Meaning

Prerelease records whether this publication is marked as a pre-release.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def prerelease : PropertyManifest where
  property := ⟨"Prerelease"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
