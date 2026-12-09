## Summary

Git Reflog.Ref Name Manifest

## Meaning

Ref Name identifies the recorded ref.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_reflog.ref)
  after := some ⟨some git_reflog.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»
```
