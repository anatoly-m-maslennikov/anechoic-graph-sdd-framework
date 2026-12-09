## Summary

Git Worktree.Head Commit ID Manifest

## Meaning

Head Commit ID identifies the commit resolved by HEAD when available.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node git_worktree.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
