## Summary

Execution Property Manifest

## Meaning

An In-Process Component runs within another Runtime's process. An Independent Runtime owns a process.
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
    rule := some (.closed_list ["In-Process", "Independent Runtime", "Root Runtime"])
  }

end Component
```
