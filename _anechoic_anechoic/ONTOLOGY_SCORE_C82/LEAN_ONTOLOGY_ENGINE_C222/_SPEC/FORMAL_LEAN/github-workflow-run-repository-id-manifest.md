## Summary

GitHub Workflow Run.Repository ID Manifest

## Meaning

Repository ID identifies the hosting repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»
```
