## Summary

GitHub Comment.Kind Manifest

## Meaning

Kind distinguishes conversation comments from review comments.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def kind : PropertyManifest where
  property := ⟨"Kind"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Conversation", "Review"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
