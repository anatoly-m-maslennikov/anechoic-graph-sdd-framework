---
Atom Family: SPEC
Atom ID: AN-S-5477
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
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
  Status: archived
  Version: 14
---

## Summary

Atom Revision Lifecycle Rules

## Meaning

All Draft revisions are editable. Assets are also editable throughout their applicable Current statuses.
A transition from Draft to a non-Archived Status validates the destination's formal content and schema.
Every transition preserves authored fields other than Status and checks the resulting population. Carrier renames follow status changes.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_revision_identity_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.derived_property_manifest_ref_id_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_filename_code_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_manifest_ticket_revision_lifecycle_manifest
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
  match ticket_role template with
  | some "Task" => some .task
  | some "Issue" => some .issue
  | some "Asset" => some .asset
  | _ => none

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  !atom_status_in_group .ticket status .complete ||
    (template.bind ticket_atom_role).any (fun role => ticket_role_allows_status role status)

def find_lifecycle_transition (lifecycle : LifecycleManifest) (family : AtomFamily)
    (from_status to_status : String) : Option LifecycleTransition := do
  guard (from_status != to_status)
  let source ← atom_status_group family from_status
  let target ← atom_status_group family to_status
  let [rule] := lifecycle.transitions.filter (fun rule => rule.matches source target) | none
  return { from_status, to_status, archive_replaced_revisions := rule.archive_replaced_revisions }

def find_ticket_lifecycle_transition (kind : TicketAtomRole) (from_status : String)
    (to_status : String) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition ticket_revision_lifecycle .ticket from_status to_status
  guard (ticket_role_allows_status kind edge.from_status &&
    ticket_role_allows_status kind edge.to_status)
  return edge

end Anechoic.Model
```
