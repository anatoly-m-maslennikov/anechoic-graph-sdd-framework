---
Atom Family: SPEC
Atom ID: AN-S-5833
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
State:
  Status: archived
  Version: 1
---

## Summary

Atom Role Consistency Population Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5476
import Anechoic.Atoms.AN_S_5478
import Anechoic.Atoms.AN_S_5674
import Anechoic.Atoms.AN_S_5788
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def atom_role_consistency : PopulationConstraint (AtomRevision × String) where
  name := "One Role per Atom ID"
  holds := List.Pairwise fun (left, left_role) (right, right_role) =>
    left.atom_id = right.atom_id → left_role = right_role

def atom_role_constraint_subject : ModelRelationFact :=
  ⟨atom_role_consistency.name, is_constraint_for, atom_revision.ref.name⟩
```

### Meaning

All revisions with the same Atom ID have the same Role.
