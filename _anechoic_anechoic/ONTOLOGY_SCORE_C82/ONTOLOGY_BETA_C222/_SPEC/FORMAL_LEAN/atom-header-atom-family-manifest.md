# Atom.Header.Atom Family Manifest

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

## Formal Validation

```lean
theorem atom_header_atom_family_shape :
    (Atom.Header.family.cardinality, Atom.Header.family.value.cardinality) = (exactly 1, exactly 1) ∧
    Atom.Header.family.value.format = AtomFamily := ⟨rfl, rfl⟩
```

```lean
theorem atom_families_are_closed :
    Atom.Header.family.value.rule = some (.closed_list [.spec, .ticket, .project_config]) := rfl
```
