# IS_SERVED_BY

## Meaning

Reverse the source and target of `SERVES`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_served_by := counterpart_relation "IS_SERVED_BY" serves
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_served_by.source).isNone

theorem is_served_by_reverses_endpoint_pairs :
    is_served_by.source.endpoints =
      serves.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_served_by_reverses_serves (facts : RelationFacts) (source target : String) :
    (match is_served_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts serves.name target source := Iff.rfl
```
