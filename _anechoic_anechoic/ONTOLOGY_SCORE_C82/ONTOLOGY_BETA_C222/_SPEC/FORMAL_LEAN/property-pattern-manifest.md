## Summary

Property Pattern Manifest

## Meaning

A Property Pattern declares an owner and the names permitted for its direct Properties.
The default is zero or more matched Properties across the Pattern. Each named Property has its own occurrence bound.

## Formal Manifest

```lean
structure PropertyPattern where
  owner : PropertyRef
  names : List String
  cardinality : Cardinality := ⟨0, none⟩

def PropertyPattern.accepts (pattern : PropertyPattern) (property : PropertyManifest) : Bool :=
  decide (property.subject = .owned (.property pattern.owner)) &&
    pattern.names.contains property.property.name
```
