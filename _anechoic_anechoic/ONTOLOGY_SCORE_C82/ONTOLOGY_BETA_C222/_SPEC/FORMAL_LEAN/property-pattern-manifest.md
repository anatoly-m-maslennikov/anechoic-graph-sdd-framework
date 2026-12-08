## Summary

Property Pattern Manifest

## Meaning

A Property Pattern declares an owner and the names permitted for its direct Properties.
Each concrete Property has its own Manifest.

## Formal Manifest

```lean
structure PropertyPattern where
  owner : PropertyRef
  names : List String

def PropertyPattern.accepts (pattern : PropertyPattern) (property : PropertyManifest) : Bool :=
  decide (property.subject = .owned (.property pattern.owner)) &&
    pattern.names.contains property.property.name
```
