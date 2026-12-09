## Summary

GitHub Release.Tag Name Manifest

## Meaning

Tag Name names the associated Git tag.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def tag_name : PropertyManifest where
  property := ⟨"Tag Name"⟩
  subject := .owned (.node github_release.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
