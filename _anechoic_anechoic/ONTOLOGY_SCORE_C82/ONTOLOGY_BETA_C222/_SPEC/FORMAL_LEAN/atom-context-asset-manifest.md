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
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
