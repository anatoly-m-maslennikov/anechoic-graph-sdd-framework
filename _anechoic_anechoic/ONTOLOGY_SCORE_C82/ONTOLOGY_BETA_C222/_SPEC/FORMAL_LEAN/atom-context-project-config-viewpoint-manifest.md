## Summary

Atom.Header.Context.Project Config.Viewpoint Manifest

## Meaning

Viewpoint identifies the Project Config's perspective.

## Formal Manifest

```lean
namespace Atom.Header.Context.«Project Config»

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Context.project_config.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.«Project Config»
```
