## Summary

GitHub Issue.Body Manifest

## Meaning

Body carries the text of the record.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["State"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
