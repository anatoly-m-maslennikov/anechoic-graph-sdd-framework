## Summary

Atom.Header.Context.Project Config Manifest

## Meaning

Project Config groups Context Properties for that role.

## Formal Manifest

```lean
namespace Atom.Header.Context

def project_config : PropertyManifest where
  property := ⟨"Project Config"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Asset")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
