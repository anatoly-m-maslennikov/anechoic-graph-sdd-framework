## Summary

Header.Relations

## Meaning

Group Relation-named Properties under Header.
Each named Property declares its own Authority and target rules.

## Formal Manifest

```lean
namespace Atom.Header

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := ⟨0, some 1⟩
  after := some ⟨some atom.ref, ["Header", "Context"]⟩
  value := { cardinality := exactly 0 }

end Atom.Header
```
