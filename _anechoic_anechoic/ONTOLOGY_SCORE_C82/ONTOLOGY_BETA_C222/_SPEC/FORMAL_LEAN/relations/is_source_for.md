# IS_SOURCE_FOR

## Meaning

Reverse the source and target of `IS_DERIVED_FROM`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_source_for := counterpart_relation "IS_SOURCE_FOR" is_derived_from
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_source_for.source).isNone

theorem is_source_for_reverses_endpoint_pairs :
    is_source_for.source.endpoints =
      is_derived_from.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_source_for_reverses_is_derived_from (facts : RelationFacts) (source target : String) :
    (match is_source_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_derived_from.name target source := Iff.rfl
```
