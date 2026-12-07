# IS_REALIZATION_OF

## Meaning

Reverse the source and target of `HAS_REALIZATION`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_realization_of := counterpart_relation "IS_REALIZATION_OF" has_realization
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_realization_of.source).isNone

theorem is_realization_of_reverses_endpoint_pairs :
    is_realization_of.source.endpoints =
      has_realization.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_realization_of_reverses_has_realization (facts : RelationFacts) (source target : String) :
    (match is_realization_of.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts has_realization.name target source := Iff.rfl
```
