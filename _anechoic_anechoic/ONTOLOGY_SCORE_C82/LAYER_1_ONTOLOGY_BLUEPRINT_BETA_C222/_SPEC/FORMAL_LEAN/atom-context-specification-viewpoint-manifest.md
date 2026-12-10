## Summary

Atom.Header.Context.Specification.Viewpoint Manifest

## Meaning

Viewpoint identifies the Specification's perspective.

## Formal Manifest

```lean
namespace Atom.Header.Context.Specification

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Context.specification.ref)
  after := some (Atom.Header.Context.specification.ref.child "Tier")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Specification
```
