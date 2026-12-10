## Summary

GitHub Workflow Run.Workflow ID Manifest

## Meaning

Workflow ID identifies the Actions workflow that ran.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def workflow_id : PropertyManifest where
  property := ⟨"Workflow ID"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»
```
