# IS_RECURSIVELY_CONTAINED_BY

## Meaning

Reverse the source and target of `CONTAINS_RECURSIVELY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_recursively_contained_by := counterpart_relation "IS_RECURSIVELY_CONTAINED_BY" contains_recursively
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_recursively_contained_by.source).isNone

theorem is_recursively_contained_by_reverses_endpoint_pairs :
    is_recursively_contained_by.source.endpoints =
      contains_recursively.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_recursively_contained_by_reverses_contains_recursively (facts : RelationFacts) (source target : String) :
    (match is_recursively_contained_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts contains_recursively.name target source := Iff.rfl
```
