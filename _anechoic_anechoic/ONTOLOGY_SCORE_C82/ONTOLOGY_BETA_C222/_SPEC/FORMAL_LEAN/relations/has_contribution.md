# HAS_CONTRIBUTION

## Meaning

Reverse the source and target of `CONTRIBUTES_TO`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_contribution := counterpart_relation "HAS_CONTRIBUTION" contributes_to
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_contribution.source).isNone

theorem has_contribution_reverses_endpoint_pairs :
    has_contribution.source.endpoints =
      contributes_to.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_contribution_reverses_contributes_to (facts : RelationFacts) (source target : String) :
    (match has_contribution.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts contributes_to.name target source := Iff.rfl
```
