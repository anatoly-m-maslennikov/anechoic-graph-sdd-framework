## Summary

GitHub Release.Published At Manifest

## Meaning

Published At records when publication occurred.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def published_at : PropertyManifest where
  property := ⟨"Published At"⟩
  subject := .owned (.node github_release.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
