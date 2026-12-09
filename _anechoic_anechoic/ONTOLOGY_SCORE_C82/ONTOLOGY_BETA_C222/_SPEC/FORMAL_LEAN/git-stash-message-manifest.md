## Summary

Git Stash.Message Manifest

## Meaning

Message carries the stash description when available.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def message : PropertyManifest where
  property := ⟨"Message"⟩
  subject := .owned (.node git_stash.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
