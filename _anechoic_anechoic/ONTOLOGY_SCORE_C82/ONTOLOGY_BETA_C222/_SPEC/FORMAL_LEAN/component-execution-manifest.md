## Summary

Execution Property Manifest

## Meaning

A Component runs within a process. An Independent Runtime owns a process.
A Root Runtime starts and manages the system's runtimes.

## Formal Manifest

```lean
namespace Component

def execution : PropertyManifest where
  property := ⟨"Execution"⟩
  subject := .owned (.node component.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Component", "Independent Runtime", "Root Runtime"])
  }

end Component
```
