## Summary

Atom.Header.Context.Asset Manifest

## Meaning

Asset groups Context Properties for that role.

## Formal Manifest

```lean
namespace Atom.Header.Context

def asset : PropertyManifest where
  property := ⟨"Asset"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Ticket")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
