## Summary

GitHub Review.State Manifest

## Meaning

State is the reported Review state.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Pull Request Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
