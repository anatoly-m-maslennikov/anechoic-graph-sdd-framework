## Summary

Atom.Header.Atom Family Manifest

## Meaning

Atom Family selects the rules for this Atom.
Its source markers are SPEC, TKT, and PROJECT_CONFIG.

## Formal Manifest

```lean
namespace Atom.Header

def family : PropertyManifest where
  property := ⟨"Atom Family"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := {
    format := AtomFamily
    cardinality := exactly 1
    rule := some (.closed_list [.spec, .ticket, .project_config])
    authority := some "SSOT"
  }

end Atom.Header
```
