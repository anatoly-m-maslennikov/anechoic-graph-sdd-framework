---
Atom Family: SPEC
Atom ID: AN-S-5480
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5480@4
  - AN-S-5480@1
  - AN-S-5480@2
  - AN-S-5480@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom Status Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5459
import Anechoic.Atoms.AN_S_5471
import Anechoic.Atoms.AN_S_5488
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5678
import Anechoic.Atoms.AN_S_5719
import Anechoic.Atoms.AN_S_5721
import Anechoic.Atoms.AN_S_5742
import Anechoic.Atoms.AN_S_5824
def atom_status_groups (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List (String × Atom.Header.Revision.StatusGroup) :=
  base_atom_status_groups ++
    (match family with
     | .spec => specification_status_groups
     | .ticket =>
         custom_ticket_statuses.foldl (fun groups status =>
           if reserved_custom_ticket_statuses.contains status || groups.any (fun entry => entry.1 == status) then
             groups
           else groups ++ [(status, .current)]) ticket_status_groups
     | .project_config => project_config_status_groups)

def allowed_atom_statuses (family : AtomFamily) (custom_ticket_statuses : List String := []) :
    List String :=
  (atom_status_groups family custom_ticket_statuses).map Prod.fst

def current_ticket_statuses (custom_ticket_statuses : List String := []) : List String :=
  ((atom_status_groups .ticket custom_ticket_statuses).filter (fun entry => entry.2 == .current)).map Prod.fst

def atom_status_constraint (custom_ticket_statuses : List String := []) :
    InstanceConstraint (AtomFamily × String) where
  name := "Atom Status by Family"
  properties := [Atom.Header.Identity.role, Atom.Header.Revision.status]
  holds := fun (family, status) => status ∈ allowed_atom_statuses family custom_ticket_statuses
```

### Meaning

An Atom's Status must be one of its family's allowed values.
The check combines the base values with the applicable family Manifest.
