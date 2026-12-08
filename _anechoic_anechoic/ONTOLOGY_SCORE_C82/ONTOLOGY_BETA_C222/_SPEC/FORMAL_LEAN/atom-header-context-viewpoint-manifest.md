## Summary

Atom.Header.Context.Viewpoint Property Manifest

## Meaning

A Specification may name its Viewpoint in Context.
When present, the Viewpoint contains one String.

## Formal Manifest

```lean
namespace Atom.Header.Context

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context
```
