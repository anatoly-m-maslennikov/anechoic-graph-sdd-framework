---
Atom Family: SPEC
Atom ID: AN-S-5477
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5477@14
  - AN-S-5477@13
  - AN-S-5477@12
  - AN-S-5477@11
  - AN-S-5477@10
  - AN-S-5477@9
  - AN-S-5477@8
  - AN-S-5477@7
  - AN-S-5477@6
  - AN-S-5477@5
  - AN-S-5477@4
  - AN-S-5477@3
  - AN-S-5477@1
  - AN-S-5477@2
State:
  Status: active
  Version: 15
---

## Summary

Atom Revision Lifecycle Rules

## Meaning

All Draft revisions are editable. Assets are also editable throughout their applicable Current statuses.
A transition from Draft to a non-Archived Status validates the destination's formal content and schema.
Every transition preserves authored fields other than Status and checks the resulting population. Carrier renames follow status changes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.derived_property_declaration_ref_id_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_status_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_lifecycle_declaration_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_filename_code_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_role_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_revision_editable (family : AtomFamily) (is_asset : Bool) (status : String) : Bool :=
  atom_status_in_group family status .editing ||
    (family == .ticket && is_asset && current_ticket_statuses.contains status &&
      ticket_role_allows_status .asset status)

def atom_revision_ref_id (revision : AtomRevision) : String :=
  let formula := Atom.Header.Revision.ref_id.formula.get (by decide)
  formula.evaluate revision

def atom_revision_filename (revision : AtomRevision) (suffix : String) : String :=
  atom_revision_ref_id revision ++ suffix ++ ".md"

def transition_requires_revision_validation (family : AtomFamily) (edge : LifecycleTransition) : Bool :=
  atom_status_in_group family edge.from_status .editing &&
    !atom_status_in_group family edge.to_status .archived

def atom_revision_status_move (family : AtomFamily) (edge : LifecycleTransition) : Bool :=
  match atom_status_group family edge.from_status, atom_status_group family edge.to_status with
  | some source, some target => edge.from_status != edge.to_status && source.allows_move target
  | _, _ => false

def ticket_atom_role (template : AtomTemplate) : Option TicketAtomRole :=
  (ticket_role template).bind TicketAtomRole.of_role_name

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  !atom_status_in_group .ticket status .complete ||
    (template.bind ticket_atom_role).any (fun role => ticket_role_allows_status role status)

def ticket_atom_revision_transitions : List LifecycleGroupTransition := [
  { from_group := .editing, to_group := .current, archive_replaced_revisions := true },
  { from_group := .current, to_group := .current },
  { from_group := .editing, to_group := .archived },
  { from_group := .current, to_group := .archived }
]

def find_lifecycle_transition (lifecycle : LifecycleDeclaration)
    (from_status to_status : String) : Option LifecycleTransition := do
  guard (from_status != to_status)
  let statuses := atom_status_groups_for_role lifecycle.atom_role
  let source ← (statuses.find? (·.1 == from_status)).map Prod.snd
  let target ← (statuses.find? (·.1 == to_status)).map Prod.snd
  let [rule] := lifecycle.transitions.filter (fun rule => rule.matches source target) | none
  return { from_status, to_status, archive_replaced_revisions := rule.archive_replaced_revisions }

end Anechoic.Model
```
