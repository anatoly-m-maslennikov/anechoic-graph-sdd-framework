## Summary

Atom.Header.Context.Ticket Manifest

## Meaning

Ticket groups Context Properties for that role.

## Formal Manifest

```lean
namespace Atom.Header.Context

def ticket : PropertyManifest where
  property := ⟨"Ticket"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Specification")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
