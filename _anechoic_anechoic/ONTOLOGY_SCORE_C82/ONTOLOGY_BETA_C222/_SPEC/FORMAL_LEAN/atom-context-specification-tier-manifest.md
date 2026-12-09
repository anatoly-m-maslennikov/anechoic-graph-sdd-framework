## Summary

Atom.Header.Context.Specification.Tier Manifest

## Meaning

Tier is an integer on a Specification. The Template can narrow its values.

## Formal Manifest

```lean
namespace Atom.Header.Context.Specification

def tier : PropertyManifest where
  property := ⟨"Tier"⟩
  subject := .owned (.property Atom.Header.Context.specification.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Specification
```
