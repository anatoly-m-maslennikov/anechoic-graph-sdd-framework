## Summary

Component Runtime Role Property

## Meaning

The Root Runtime starts and manages the system's runtimes.

## Formal Manifest

```lean
namespace Component.Parameters

def runtime_role : PropertyManifest where
  property := ⟨"Runtime Role"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Execution")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Root Runtime"])
  }

end Component.Parameters
```
