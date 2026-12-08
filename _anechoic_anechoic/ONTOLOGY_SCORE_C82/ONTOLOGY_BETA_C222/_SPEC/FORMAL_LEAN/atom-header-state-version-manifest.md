## Summary

Atom.Header.State.Version Manifest

## Meaning

Version distinguishes revisions of the same Atom.
An exact revision reference pairs Version with Atom ID.

## Formal Manifest

```lean
namespace Atom.Header.State

def version : PropertyManifest where
  property := ⟨"Version"⟩
  subject := .owned (.property Atom.Header.state.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "State", "Status"]⟩
  value := {
    format := Nat
    authority := some "SSOT"
    cardinality := exactly 1
    rule := some (.predicate (fun version => 1 ≤ version) (fun _ => inferInstance) (some 1))
  }

end Atom.Header.State
```
