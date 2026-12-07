# IS_PROPERTY_OF

## Meaning

Bind an owned Property to one Node or Property.
Declare a global Property at Model scope.

## Formal Manifest

```lean
def is_property_of : Relation where
  name := "IS_PROPERTY_OF"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Node", "Property"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, other_count := some ⟨0, some 1⟩ }
  ]
  short_notations := [⟨.canonical, ".", .target_then_source⟩]
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_property_of).isNone
```
