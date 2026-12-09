## Summary

Atom.Header.Context.Ticket.Label Manifest

## Meaning

Label gives a Ticket a navigation value.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket

def label : PropertyManifest where
  property := ⟨"Label"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket
```
