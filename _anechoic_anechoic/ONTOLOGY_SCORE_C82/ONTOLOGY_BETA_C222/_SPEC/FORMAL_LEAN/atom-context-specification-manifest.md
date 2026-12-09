## Summary

Atom.Header.Context.Specification Manifest

## Meaning

Specification groups Context Properties for that role.

## Formal Manifest

```lean
namespace Atom.Header.Context

def specification : PropertyManifest where
  property := ⟨"Specification"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Template")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
