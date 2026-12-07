# Carrier Manifest

## Meaning

A Carrier holds or represents an entity.
The representation and the entity each have their own identity.

## Formal Manifest

```lean
def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩
```

## Formal Validation

```lean
theorem carrier_parent_is_direct :
    (carrier_parent.relation.name, carrier_parent.target) =
    (is_contained_by.name, anechoic_model.address) := rfl
```
