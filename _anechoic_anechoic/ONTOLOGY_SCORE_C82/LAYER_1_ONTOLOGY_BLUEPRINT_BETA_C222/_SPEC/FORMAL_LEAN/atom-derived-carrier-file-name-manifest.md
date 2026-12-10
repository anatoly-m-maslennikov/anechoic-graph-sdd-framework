## Summary

Name Property Manifest

## Meaning

Name describes the expected filename from revision identity, template or navigation tokens, and Summary.

## Formal Manifest

```lean
namespace Atom.Derived.Carrier.File

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  after := some (Atom.Derived.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File
```
