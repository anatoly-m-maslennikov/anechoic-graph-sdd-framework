## Summary

Git Tag.Ref Name Manifest

## Meaning

Ref Name is the full name of the Tag ref.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Tag»
```
