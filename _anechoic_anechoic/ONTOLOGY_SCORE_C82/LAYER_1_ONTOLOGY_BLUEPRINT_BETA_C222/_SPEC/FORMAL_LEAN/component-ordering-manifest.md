## Summary

Component Ordering Manifest

## Meaning

Ordering declares whether the Component participates in sibling layer order.

## Formal Manifest

```lean
namespace Component.Parameters

def ordering : PropertyManifest where
  property := ⟨"Ordering"⟩
  subject := .owned (.property Component.parameters.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Ordered", "Unordered"])
  }

end Component.Parameters
```
