## Summary

Language Property Manifest

## Meaning

Language identifies the source language of a Module.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node module_node.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»
```
