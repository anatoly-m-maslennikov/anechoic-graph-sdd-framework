## Summary

GitHub Workflow Artifact.Name Manifest

## Meaning

Name identifies the Artifact within the Workflow Run.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Workflow Run ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»
```
