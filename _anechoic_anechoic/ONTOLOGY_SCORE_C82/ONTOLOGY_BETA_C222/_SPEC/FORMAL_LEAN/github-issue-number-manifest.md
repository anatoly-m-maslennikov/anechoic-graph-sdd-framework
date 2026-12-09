## Summary

GitHub Issue.Number Manifest

## Meaning

Number identifies the record within its GitHub repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def number : PropertyManifest where
  property := ⟨"Number"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
