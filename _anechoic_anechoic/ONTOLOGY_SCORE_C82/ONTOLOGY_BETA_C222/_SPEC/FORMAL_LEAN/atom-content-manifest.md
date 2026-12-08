## Summary

Atom.Content Manifest

## Meaning

Content holds the body of an Atom.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  after := some Atom.header.ref
  value := { cardinality := exactly 0 }

end Atom
```
