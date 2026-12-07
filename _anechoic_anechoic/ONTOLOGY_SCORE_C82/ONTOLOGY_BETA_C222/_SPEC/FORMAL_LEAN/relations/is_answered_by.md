# IS_ANSWERED_BY

## Meaning

Reverse the source and target of `ANSWERS`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_answered_by := counterpart_relation "IS_ANSWERED_BY" answers
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_answered_by.source).isNone

theorem is_answered_by_reverses_endpoint_pairs :
    is_answered_by.source.endpoints =
      answers.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_answered_by_reverses_answers (facts : RelationFacts) (source target : String) :
    (match is_answered_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts answers.name target source := Iff.rfl
```
