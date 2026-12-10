## Summary

Git Commit.Object ID Manifest

## Meaning

Object ID is the full Git object ID of this commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def object_id : PropertyManifest where
  property := ⟨"Object ID"⟩
  subject := .owned (.node git_commit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
