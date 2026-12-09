## Summary

Git Commit.Committed At Manifest

## Meaning

Committed At is the timestamp recorded for the committer.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committed_at : PropertyManifest where
  property := ⟨"Committed At"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Authored At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
