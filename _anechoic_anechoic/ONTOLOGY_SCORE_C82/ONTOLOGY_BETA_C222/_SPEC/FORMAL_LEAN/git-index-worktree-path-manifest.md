## Summary

Git Index.Worktree Path Manifest

## Meaning

Worktree Path identifies the Worktree whose Index this is.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_index.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»
```
