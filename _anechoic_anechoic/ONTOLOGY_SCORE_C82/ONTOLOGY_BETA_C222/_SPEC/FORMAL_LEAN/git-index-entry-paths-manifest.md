## Summary

Git Index.Entry Paths Manifest

## Meaning

Entry Paths list the paths observed in the Index, including paths that have no staged change.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def entry_paths : PropertyManifest where
  property := ⟨"Entry Paths"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Worktree Path"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := ⟨0, none⟩, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»
```
