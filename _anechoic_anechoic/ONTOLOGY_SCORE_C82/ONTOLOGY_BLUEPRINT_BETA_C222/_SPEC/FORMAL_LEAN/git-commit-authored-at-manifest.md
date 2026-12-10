## Summary

Git Commit.Authored At Manifest

## Meaning

Authored At is the timestamp recorded for the author.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def authored_at : PropertyManifest where
  property := ⟨"Authored At"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Committer"]⟩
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
