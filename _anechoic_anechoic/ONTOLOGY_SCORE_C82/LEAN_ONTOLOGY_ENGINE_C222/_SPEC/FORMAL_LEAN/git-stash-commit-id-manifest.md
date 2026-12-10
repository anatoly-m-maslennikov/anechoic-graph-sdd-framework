## Summary

Git Stash.Commit ID Manifest

## Meaning

Commit ID identifies the Git commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Selector"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
