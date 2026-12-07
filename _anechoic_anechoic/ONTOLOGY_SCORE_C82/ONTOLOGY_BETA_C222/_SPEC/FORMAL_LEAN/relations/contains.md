# CONTAINS

## Meaning

Reverse the source and target of `IS_CONTAINED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def contains := counterpart_relation "CONTAINS" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check contains.source).isNone

theorem contains_reverses_endpoint_pairs :
    contains.source.endpoints =
      is_contained_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem contains_reverses_is_contained_by (facts : RelationFacts) (source target : String) :
    (match contains.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_contained_by.name target source := Iff.rfl
```
