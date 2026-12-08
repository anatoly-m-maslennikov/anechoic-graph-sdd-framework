## Summary

Model Property Manifest

## Meaning

Model Property specializes Property.
It describes metadata declared at Model scope.

## Formal Manifest

```lean
def model_property_parent : ModelRelationFact :=
  ⟨"Model Property", is_narrower_than, "Property"⟩
```
