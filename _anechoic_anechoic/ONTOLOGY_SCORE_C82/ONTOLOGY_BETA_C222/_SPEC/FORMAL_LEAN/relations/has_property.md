# HAS_PROPERTY

## Meaning

Reverse the source and target of `IS_PROPERTY_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_property := counterpart_relation "HAS_PROPERTY" is_property_of
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_property.source).isNone

theorem has_property_reverses_endpoint_pairs :
    has_property.source.endpoints =
      is_property_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_property_reverses_is_property_of (facts : RelationFacts) (source target : String) :
    (match has_property.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_property_of.name target source := Iff.rfl
```
