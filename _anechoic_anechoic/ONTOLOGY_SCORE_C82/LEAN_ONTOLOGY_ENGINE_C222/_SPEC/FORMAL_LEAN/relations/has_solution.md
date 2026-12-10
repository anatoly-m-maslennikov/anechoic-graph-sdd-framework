## Summary

has_solution

## Meaning

`IS_SOLUTION_FOR <--> has_solution` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_solution := counterpart_relation "has_solution" is_solution_for
```
