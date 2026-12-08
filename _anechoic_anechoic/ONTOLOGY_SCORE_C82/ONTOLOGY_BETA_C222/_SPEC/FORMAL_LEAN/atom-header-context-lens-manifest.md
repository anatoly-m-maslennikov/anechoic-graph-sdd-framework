## Summary

Atom.Header.Context.Lens Property Manifest

## Meaning

A Specification may name its Lens in Context.
When present, the Lens contains one String.

## Formal Manifest

```lean
namespace Atom.Header.Context

def lens : PropertyManifest where
  property := ⟨"Lens"⟩
  subject := .owned (.property Atom.Header.context.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context
```
