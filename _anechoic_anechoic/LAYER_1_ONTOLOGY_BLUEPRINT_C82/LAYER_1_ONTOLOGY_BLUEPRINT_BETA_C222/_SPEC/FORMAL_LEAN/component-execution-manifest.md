## Summary

Execution Property Manifest

## Meaning

In-Process Components share a process. A Process Component owns a process.

## Formal Manifest

```lean
namespace Component.Parameters

def execution : PropertyManifest where
  property := ⟨"Execution"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Layer")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["In-Process", "Process"])
  }

end Component.Parameters
```
