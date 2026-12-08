## Summary

HAS_SOLUTION

## Meaning

Reverse the source and target of `IS_SOLUTION_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_solution := counterpart_relation "HAS_SOLUTION" is_solution_for

def has_solution_parent : ModelRelationFact :=
  relation_instance_parent has_solution.source
```
