## Summary

GitHub Pull Request.Head Commit ID Manifest

## Meaning

Head Commit ID identifies the current head commit.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
