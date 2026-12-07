# HAS_SSOT_CARRIER

## Meaning

Reverse the source and target of `CARRIES_SSOT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_ssot_carrier := counterpart_relation "HAS_SSOT_CARRIER" carries_ssot_for
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_ssot_carrier.source).isNone

theorem has_ssot_carrier_reverses_endpoint_pairs :
    has_ssot_carrier.source.endpoints =
      carries_ssot_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_ssot_carrier_reverses_carries_ssot_for (facts : RelationFacts) (source target : String) :
    (match has_ssot_carrier.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts carries_ssot_for.name target source := Iff.rfl
```
