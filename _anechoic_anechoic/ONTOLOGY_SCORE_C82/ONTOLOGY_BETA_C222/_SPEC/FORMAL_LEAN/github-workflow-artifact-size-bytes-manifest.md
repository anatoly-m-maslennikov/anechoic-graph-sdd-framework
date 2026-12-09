## Summary

GitHub Workflow Artifact.Size Bytes Manifest

## Meaning

Size Bytes measures the retained asset in bytes.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def size_bytes : PropertyManifest where
  property := ⟨"Size Bytes"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»
```
