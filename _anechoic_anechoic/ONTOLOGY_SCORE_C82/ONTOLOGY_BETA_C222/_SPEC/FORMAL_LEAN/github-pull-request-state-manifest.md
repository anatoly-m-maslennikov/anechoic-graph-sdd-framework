## Summary

GitHub Pull Request.State Manifest

## Meaning

State records whether the item is open or closed.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Title"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["open", "closed"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
