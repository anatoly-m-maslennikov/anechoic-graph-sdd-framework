## Summary

GitHub Pull Request.Number Manifest

## Meaning

Number identifies the record within its GitHub repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def number : PropertyManifest where
  property := ⟨"Number"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
