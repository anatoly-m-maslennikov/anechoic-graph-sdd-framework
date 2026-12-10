## Summary

Path Property Manifest

## Meaning

Path describes the expected file location from the Atom and its declared placement.

## Formal Manifest

```lean
namespace Atom.Derived.Carrier.File

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File
```
