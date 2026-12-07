# IS_REPLACED_BY

## Meaning

Reverse the source and target of `IS_REPLACEMENT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_replaced_by := counterpart_relation "IS_REPLACED_BY" is_replacement_for
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_replaced_by.source).isNone

theorem is_replaced_by_reverses_endpoint_pairs :
    is_replaced_by.source.endpoints =
      is_replacement_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_replaced_by_reverses_is_replacement_for (facts : RelationFacts) (source target : String) :
    (match is_replaced_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_replacement_for.name target source := Iff.rfl
```
