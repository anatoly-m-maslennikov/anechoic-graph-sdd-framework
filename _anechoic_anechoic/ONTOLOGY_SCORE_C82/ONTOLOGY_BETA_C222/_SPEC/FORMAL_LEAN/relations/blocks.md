# BLOCKS

## Meaning

Reverse the source and target of `IS_BLOCKED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def blocks := counterpart_relation "BLOCKS" is_blocked_by
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check blocks.source).isNone

theorem blocks_reverses_endpoint_pairs :
    blocks.source.endpoints =
      is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem blocks_reverses_is_blocked_by (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_blocked_by.name target source := Iff.rfl
```
