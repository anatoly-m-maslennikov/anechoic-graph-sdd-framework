## Summary

HAS_SOLUTION

## Meaning

`IS_SOLUTION_FOR <--> HAS_SOLUTION` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_solution := counterpart_relation "HAS_SOLUTION" is_solution_for
```
