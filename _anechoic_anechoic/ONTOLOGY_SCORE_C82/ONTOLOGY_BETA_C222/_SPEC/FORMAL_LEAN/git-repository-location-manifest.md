## Summary

Git Repository.Location Manifest

## Meaning

Location identifies this repository by local location or remote address.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Repository»

def location : PropertyManifest where
  property := ⟨"Location"⟩
  subject := .owned (.node git_repository.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Repository»
```
