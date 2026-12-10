## Summary

Git Remote-tracking Ref.Ref Name Manifest

## Meaning

Ref Name is the full local remote-tracking ref name.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Remote Name"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»
```
