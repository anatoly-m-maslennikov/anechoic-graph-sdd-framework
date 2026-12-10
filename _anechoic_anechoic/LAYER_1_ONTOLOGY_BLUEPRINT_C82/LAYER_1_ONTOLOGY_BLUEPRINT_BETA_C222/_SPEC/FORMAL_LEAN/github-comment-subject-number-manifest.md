## Summary

GitHub Comment.Subject Number Manifest

## Meaning

Subject Number identifies the issue or pull request within the repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def subject_number : PropertyManifest where
  property := ⟨"Subject Number"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Kind"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
