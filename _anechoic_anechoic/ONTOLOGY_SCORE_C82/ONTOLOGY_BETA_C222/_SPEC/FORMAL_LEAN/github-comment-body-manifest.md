## Summary

GitHub Comment.Body Manifest

## Meaning

Body carries the comment text.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_comment.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
