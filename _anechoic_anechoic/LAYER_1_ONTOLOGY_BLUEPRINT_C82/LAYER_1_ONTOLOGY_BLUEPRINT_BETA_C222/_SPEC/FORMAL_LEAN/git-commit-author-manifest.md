## Summary

Git Commit.Author Manifest

## Meaning

Author names the author recorded in the commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def author : PropertyManifest where
  property := ⟨"Author"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Parent IDs"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
