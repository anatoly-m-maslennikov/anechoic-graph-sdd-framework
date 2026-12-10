## Summary

Atom.Header.Context.Ticket.Target Manifest

## Meaning

A Ticket Target names a Component, an API Endpoint, or both.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket

def target : PropertyManifest where
  property := ⟨"Target"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  after := some (Atom.Header.Context.ticket.ref.child "Priority")
  value := { cardinality := exactly 0 }

end Atom.Header.Context.Ticket
```
