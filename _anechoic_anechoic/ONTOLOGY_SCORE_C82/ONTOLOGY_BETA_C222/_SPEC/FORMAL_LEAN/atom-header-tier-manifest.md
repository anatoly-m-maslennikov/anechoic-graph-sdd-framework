# Atom.Header.Tier Property Manifest

## Meaning

Tier is an integer on a Specification.
The Specification Template supplies any narrower rule.

## Formal Manifest

```lean
namespace Atom.Header

def tier : PropertyManifest where
  property := ⟨"Tier"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := ⟨0, some 1⟩
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header
```

## Formal Validation

```lean
theorem tier_property_shape :
    Atom.Header.tier.value.format = Int ∧
    Atom.Header.tier.value.cardinality = exactly 1 := ⟨rfl, rfl⟩
```
