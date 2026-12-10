## Summary

Git Tag.Target Object ID Manifest

## Meaning

Target Object ID identifies the object explicitly tagged.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def target_object_id : PropertyManifest where
  property := ⟨"Target Object ID"⟩
  subject := .owned (.node git_tag.ref)
  after := some ⟨some git_tag.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Tag»
```
