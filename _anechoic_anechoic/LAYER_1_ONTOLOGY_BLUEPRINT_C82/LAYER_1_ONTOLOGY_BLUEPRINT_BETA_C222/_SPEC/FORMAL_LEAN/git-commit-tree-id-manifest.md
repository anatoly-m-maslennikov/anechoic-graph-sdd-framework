## Summary

Git Commit.Tree ID Manifest

## Meaning

Tree ID identifies the root snapshot of this commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def tree_id : PropertyManifest where
  property := ⟨"Tree ID"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Object ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
