## Summary

Atom.Content.Summary Manifest

## Meaning

Summary gives the Atom a short name.
A Draft may omit it. Later statuses require a Summary that supplies a filename slug.

## Formal Manifest

```lean
namespace Atom.Content

def summary : PropertyManifest where
  property := ⟨"Summary"⟩
  subject := .owned (.property Atom.content.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Content
```
