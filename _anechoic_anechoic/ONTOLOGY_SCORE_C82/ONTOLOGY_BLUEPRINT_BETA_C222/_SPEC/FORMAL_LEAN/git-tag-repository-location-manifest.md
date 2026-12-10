## Summary

Git Tag.Repository Location Manifest

## Meaning

Repository Location identifies the relevant local repository or remote address.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Tag»

def repository_location : PropertyManifest where
  property := ⟨"Repository Location"⟩
  subject := .owned (.node git_tag.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Tag»
```
