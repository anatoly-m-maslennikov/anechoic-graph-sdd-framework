# HAS_PROCESS_STARTED_BY

## Meaning

Reverse the source and target of `STARTS_PROCESS_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_process_started_by := counterpart_relation "HAS_PROCESS_STARTED_BY" starts_process_of
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_process_started_by.source).isNone

theorem has_process_started_by_reverses_endpoint_pairs :
    has_process_started_by.source.endpoints =
      starts_process_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_process_started_by_reverses_starts_process_of (facts : RelationFacts) (source target : String) :
    (match has_process_started_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts starts_process_of.name target source := Iff.rfl
```
