# IS_PARENT_FOR

## Meaning

Reverse the source and target of `IS_CHILD_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_for := counterpart_relation "IS_PARENT_FOR" is_child_of
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_parent_for.source).isNone

theorem is_parent_for_reverses_endpoint_pairs :
    is_parent_for.source.endpoints =
      is_child_of.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_parent_for_reverses_is_child_of (facts : RelationFacts) (source target : String) :
    (match is_parent_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_child_of.name target source := Iff.rfl
```
