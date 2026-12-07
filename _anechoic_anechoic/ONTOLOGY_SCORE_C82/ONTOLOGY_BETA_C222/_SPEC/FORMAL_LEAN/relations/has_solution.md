# HAS_SOLUTION

## Meaning

Reverse the source and target of `IS_SOLUTION_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_solution := counterpart_relation "HAS_SOLUTION" is_solution_for
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_solution.source).isNone

theorem has_solution_reverses_endpoint_pairs :
    has_solution.source.endpoints =
      is_solution_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_solution_reverses_is_solution_for (facts : RelationFacts) (source target : String) :
    (match has_solution.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_solution_for.name target source := Iff.rfl
```
