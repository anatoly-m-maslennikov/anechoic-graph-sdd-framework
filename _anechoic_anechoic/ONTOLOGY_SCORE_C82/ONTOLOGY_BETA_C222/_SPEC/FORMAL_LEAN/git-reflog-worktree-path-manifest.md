## Summary

Git Reflog.Worktree Path Manifest

## Meaning

Worktree Path identifies the Worktree for a per-Worktree ref.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Reflog»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_reflog.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Reflog»
```
