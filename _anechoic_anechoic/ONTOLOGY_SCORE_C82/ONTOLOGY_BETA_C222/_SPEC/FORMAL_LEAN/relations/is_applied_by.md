# IS_APPLIED_BY

## Meaning

Reverse the source and target of `APPLIES`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_applied_by := counterpart_relation "IS_APPLIED_BY" applies
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_applied_by.source).isNone

theorem is_applied_by_reverses_endpoint_pairs :
    is_applied_by.source.endpoints =
      applies.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_applied_by_reverses_applies (facts : RelationFacts) (source target : String) :
    (match is_applied_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts applies.name target source := Iff.rfl
```
