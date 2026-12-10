## Summary

Git Branch.Ref Name Manifest

## Meaning

Ref Name is the full name of the Branch ref.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Branch»
```
