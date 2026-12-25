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
  - AN-S-5482@2
  - AN-S-5482@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom Summary Consistency Population Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5476
import Anechoic.Atoms.AN_S_5478
import Anechoic.Atoms.AN_S_5674
import Anechoic.Atoms.AN_S_5788
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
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
