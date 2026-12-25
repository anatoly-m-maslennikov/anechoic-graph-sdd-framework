---
Atom Family: SPEC
Atom ID: AN-S-5482
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5482@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Summary Consistency Population Constraint Manifest

## Formal Manifest

```lean
def atom_summary_consistency : PopulationConstraint (AtomRevision × Option String) where
  name := "One Summary per Atom ID"
  holds := List.Pairwise fun (left, left_summary) (right, right_summary) =>
    left.atom_id = right.atom_id →
      match left_summary, right_summary with
      | some first, some second => first = second
      | _, _ => True

def atom_summary_constraint_subject : ModelRelationFact :=
  ⟨atom_summary_consistency.name, is_constraint_for, atom_revision.ref.name⟩
```

### Meaning

Revisions of the same Atom ID agree on any Summary they declare.
A Draft can omit Summary.
