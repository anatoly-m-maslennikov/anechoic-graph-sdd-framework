## Summary

Git Branch.Commit ID Manifest

## Meaning

Commit ID identifies the Git commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Branch»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node git_branch.ref)
  after := some ⟨some git_branch.ref, ["Ref Name"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Branch»
```
