## Summary

Atom.Header.Context.Ticket.Priority Manifest

## Meaning

A Ticket can declare one integer Priority.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket

def priority : PropertyManifest where
  property := ⟨"Priority"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  after := some (Atom.Header.Context.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket
```
