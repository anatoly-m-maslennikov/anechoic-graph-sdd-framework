## Summary

Scope Property Manifest

## Meaning

A Ticket can use Scope to identify one Component or API Endpoint.

## Formal Manifest

```lean
namespace Atom.Header.Context

def scope : PropertyManifest where
  property := ⟨"Scope"⟩
  subject := .owned (.property Atom.Header.context.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (value : String) =>
      let digits := if value.startsWith "EP" then (value.drop 2).toString
        else if value.startsWith "C" then (value.drop 1).toString else ""
      (!digits.isEmpty && digits.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Context
```
