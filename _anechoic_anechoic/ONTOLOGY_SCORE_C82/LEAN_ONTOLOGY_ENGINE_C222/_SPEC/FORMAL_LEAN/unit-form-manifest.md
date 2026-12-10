## Summary

Form Property Manifest

## Meaning

Form distinguishes a class, function, or method.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

def form : PropertyManifest where
  property := ⟨"Form"⟩
  subject := .owned (.node unit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["class", "function", "method"])
  }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»
```
