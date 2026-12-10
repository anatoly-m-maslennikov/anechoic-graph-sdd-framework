## Summary

Git Stash.Selector Manifest

## Meaning

Selector is the stash reference at the observed repository state.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def selector : PropertyManifest where
  property := ⟨"Selector"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
