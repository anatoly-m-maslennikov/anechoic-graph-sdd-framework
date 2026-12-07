# HAS_STATE_WRITER

## Meaning

Reverse the source and target of `WRITES_STATE_OWNED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_writer := counterpart_relation "HAS_STATE_WRITER" writes_state_owned_by
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_state_writer.source).isNone

theorem has_state_writer_reverses_endpoint_pairs :
    has_state_writer.source.endpoints =
      writes_state_owned_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_state_writer_reverses_writes_state_owned_by (facts : RelationFacts) (source target : String) :
    (match has_state_writer.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts writes_state_owned_by.name target source := Iff.rfl
```
