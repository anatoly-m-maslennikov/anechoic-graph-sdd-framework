# HAS_STATE_READER

## Meaning

Reverse the source and target of `READS_STATE_OWNED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_reader := counterpart_relation "HAS_STATE_READER" reads_state_owned_by
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_state_reader.source).isNone

theorem has_state_reader_reverses_endpoint_pairs :
    has_state_reader.source.endpoints =
      reads_state_owned_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_state_reader_reverses_reads_state_owned_by (facts : RelationFacts) (source target : String) :
    (match has_state_reader.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts reads_state_owned_by.name target source := Iff.rfl
```
