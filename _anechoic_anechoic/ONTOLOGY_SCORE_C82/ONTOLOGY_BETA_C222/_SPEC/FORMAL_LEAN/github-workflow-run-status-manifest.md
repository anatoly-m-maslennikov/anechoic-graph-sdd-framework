## Summary

GitHub Workflow Run.Status Manifest

## Meaning

Status records the reported progress state.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Attempt"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»
```
