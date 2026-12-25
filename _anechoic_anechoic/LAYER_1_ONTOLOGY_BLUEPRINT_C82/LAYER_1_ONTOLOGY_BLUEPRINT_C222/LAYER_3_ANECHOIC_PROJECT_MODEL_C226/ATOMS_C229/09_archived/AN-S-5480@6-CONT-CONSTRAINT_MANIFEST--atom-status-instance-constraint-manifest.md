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
  - AN-S-5480@5
  - AN-S-5480@4
  - AN-S-5480@1
  - AN-S-5480@2
  - AN-S-5480@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom Status Instance Constraint Manifest

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_atom_family_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_manifest_atom_header_state_status_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_base_status_values_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_manifest_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_project_config_status_values_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_status_values_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_status_values_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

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

end Anechoic.Model
```

### Meaning

An Atom's Status must be one of its family's allowed values.
The check combines the base values with the applicable family Manifest.
