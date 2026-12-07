# Model Property Manifest

## Meaning

Model Property specializes Property.
It describes metadata declared at Model scope.

## Formal Manifest

```lean
def model_property_parent : ModelRelationFact :=
  ⟨"Model Property", is_narrower_than, "Property"⟩
```

## Formal Validation

```lean
theorem model_property_parent_is_direct :
    (model_property_parent.relation.name, model_property_parent.target) =
    (is_narrower_than.name, property_parent.source) := rfl
```
