## Summary

Git Commit.Committer Manifest

## Meaning

Committer names the committer recorded in the commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def committer : PropertyManifest where
  property := ⟨"Committer"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Author"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
