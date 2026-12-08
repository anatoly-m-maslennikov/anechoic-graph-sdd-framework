---
atom_family: SPEC
atom_id: AN-S-5209
concern:
  subject: Scoped Invariants
  path: Model/Graph/eDSL/Classes
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_edsl
  viewpoint: DOM/CONT
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T11:13:33.026234+00:00"
---

## Summary

Define scoped invariant declarations

## Formal Manifest

```python anechoic-edsl
class ScopedInvariants:
    bearer = NodeConstraints
    fields = (population_unique, invariants)
    population_unique_required = ("scope", "keys")
    population_unique_optional = ("status", "status_group", "single_value_paths")
    set_constraint = SetConstraint
    set_constraint_required = ("object", "subject", "require")
    predicate = pairwise_nested_or_disjoint
    predicate_keywords = ("sets",)
    viewpoint_expansion = expand_viewpoints
    viewpoint_expansion_keywords = ("entries", "catalog", "groups", "mode")
    viewpoint_expansion_modes = ("atomic",)
```

## Formal Claim Explanation

A scoped invariant declares which records to compare and what must hold
across those records. The compiler resolves scopes, property paths, and
status groups against the admitted Model. The status and status-group
filters are mutually exclusive.

A uniqueness check compares key tuples within each scope.

A Set Constraint binds one instance of its declared object type. Its
subject is the collection resolved for that instance. Its requirement
applies to that collection. A pairwise predicate compares distinct
entries from one subject collection.

Each result identifies the invariant, its scope or object, and the
conflicting records or selections.

Evaluate all inputs against the same candidate generation. A check that
requires missing input reports its scope as incomplete.
