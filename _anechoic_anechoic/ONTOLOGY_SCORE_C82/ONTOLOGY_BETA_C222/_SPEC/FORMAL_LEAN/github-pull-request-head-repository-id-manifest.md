## Summary

GitHub Pull Request.Head Repository ID Manifest

## Meaning

Head Repository ID identifies the source repository when available.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_repository_id : PropertyManifest where
  property := ⟨"Head Repository ID"⟩
  subject := .owned (.node github_pull_request.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
