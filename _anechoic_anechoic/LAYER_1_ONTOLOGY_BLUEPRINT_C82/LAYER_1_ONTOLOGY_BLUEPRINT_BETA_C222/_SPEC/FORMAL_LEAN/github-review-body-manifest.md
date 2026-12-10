## Summary

GitHub Review.Body Manifest

## Meaning

Body carries the text of the record.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
