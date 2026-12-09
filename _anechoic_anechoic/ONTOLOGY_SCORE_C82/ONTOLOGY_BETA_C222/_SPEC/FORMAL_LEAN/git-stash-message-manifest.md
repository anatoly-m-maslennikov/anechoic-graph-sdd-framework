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
  after := some ⟨some git_stash.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
