# HAS_NARROWER

## Meaning

Reverse the source and target of `IS_NARROWER_THAN`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_narrower := counterpart_relation "HAS_NARROWER" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_narrower.source).isNone

theorem has_narrower_reverses_endpoint_pairs :
    has_narrower.source.endpoints =
      is_narrower_than.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_narrower_reverses_is_narrower_than (facts : RelationFacts) (source target : String) :
    (match has_narrower.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_narrower_than.name target source := Iff.rfl
```
