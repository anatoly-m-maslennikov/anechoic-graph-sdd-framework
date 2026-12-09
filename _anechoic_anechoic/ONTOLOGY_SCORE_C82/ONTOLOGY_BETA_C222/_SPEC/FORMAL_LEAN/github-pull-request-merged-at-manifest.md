## Summary

GitHub Pull Request.Merged At Manifest

## Meaning

Merged At records when the pull request was merged.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def merged_at : PropertyManifest where
  property := ⟨"Merged At"⟩
  subject := .owned (.node github_pull_request.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
