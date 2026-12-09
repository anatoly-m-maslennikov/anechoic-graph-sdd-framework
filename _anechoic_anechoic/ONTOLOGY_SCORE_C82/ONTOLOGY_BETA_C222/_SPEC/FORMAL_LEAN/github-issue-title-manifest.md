## Summary

GitHub Issue.Title Manifest

## Meaning

Title gives the record its displayed name.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
