---
Atom Family: SPEC
Atom ID: AN-S-5480
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5480@9
  - AN-S-5480@8
  - AN-S-5480@7
  - AN-S-5480@6
  - AN-S-5480@5
  - AN-S-5480@4
  - AN-S-5480@1
  - AN-S-5480@2
  - AN-S-5480@3
State:
  Status: active
  Version: 10
---

## Summary

Atom Status Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_family_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_status_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_base_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_project_config_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_status_values_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_status_groups (family : AtomFamily) :
    List (String × Atom.Header.Revision.StatusGroup) :=
  base_atom_status_groups ++
    (match family with
     | .spec => specification_status_groups
     | .ticket => ticket_status_groups
     | .project_config => project_config_status_groups)

def allowed_atom_statuses (family : AtomFamily) : List String :=
  (atom_status_groups family).map Prod.fst

def atom_status_group (family : AtomFamily) (status : String) : Option Atom.Header.Revision.StatusGroup :=
  ((atom_status_groups family).find? (·.1 == status)).map Prod.snd

def atom_status_in_group (family : AtomFamily) (status : String)
    (group : Atom.Header.Revision.StatusGroup) : Bool :=
  (atom_status_group family status).any (·.is_within group)

def atom_statuses_in_group (family : AtomFamily) (group : Atom.Header.Revision.StatusGroup) : List String :=
  (atom_status_groups family).filterMap fun (status, direct_group) =>
    if direct_group.is_within group then some status else none

def current_ticket_statuses : List String :=
  atom_statuses_in_group .ticket .current

def ticket_role_allows_status (role : TicketAtomRole) (status : String) : Bool :=
  let completion_status := match role with
    | .task | .asset => "done"
    | .issue => "resolved"
  (allowed_atom_statuses .ticket).contains status &&
    (!atom_status_in_group .ticket status .complete || status == "canceled" || status == completion_status)

def atom_status_groups_for_role (role : String) : List (String × Atom.Header.Revision.StatusGroup) :=
  match atom_role_family role with
  | none => []
  | some .ticket =>
    (atom_status_groups .ticket).filter fun (status, _) =>
      (TicketAtomRole.of_role_name role).any (fun ticket_role => ticket_role_allows_status ticket_role status)
  | some family => atom_status_groups family

def atom_status_constraint : InstanceConstraint (AtomFamily × String) where
  name := "Atom Status by Family"
  properties := [Atom.Header.Identity.role, Atom.Header.Revision.status]
  holds := fun (family, status) => status ∈ allowed_atom_statuses family

end Anechoic.Model
```

### Meaning

An Atom's Status must be one of its family's allowed values.
The check combines the base values with the applicable family Declaration. Every allowed Status has one direct group. A Ticket's Role determines whether it can use Done or Resolved. All Ticket Roles can use Canceled.
