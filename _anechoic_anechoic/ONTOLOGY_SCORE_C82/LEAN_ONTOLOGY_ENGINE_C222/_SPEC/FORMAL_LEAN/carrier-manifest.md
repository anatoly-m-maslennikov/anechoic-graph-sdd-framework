## Summary

Carrier Manifest

## Meaning

A Carrier holds or represents an entity.
The representation and the entity each have their own identity.

## Formal Manifest

```lean
def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩
```
