## Summary

Atom.Header.Context.Ticket.Target.Component Manifest

## Meaning

Component is the ID of the Target Component.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket.Target

def component : PropertyManifest where
  property := ⟨"Component"⟩
  subject := .owned (.property Atom.Header.Context.Ticket.target.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (value.startsWith "C" && value.length > 1 &&
        (value.drop 1).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Context.Ticket.Target
```
