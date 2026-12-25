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
  Version: 9
---

## Summary

Atom Revision Lifecycle Rules

## Meaning

All Draft revisions are editable. Assets are also editable throughout their applicable Current statuses.
A transition from Draft validates the destination's formal content and schema.
Every transition preserves authored fields other than Status and checks the resulting population. Carrier renames follow status changes.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_revision_identity_population_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_filename_code_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_manifest_ticket_revision_lifecycle_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  match kind with
  | .task => status != "resolved"
  | .issue => status != "done"
  | .asset => status != "resolved"

def atom_revision_editable (family : AtomFamily) (is_asset : Bool) (status : String) : Bool :=
  status == "draft" ||
    (family == .ticket && is_asset && current_ticket_statuses.contains status &&
      ticket_revision_status_applicable .asset status)

def atom_revision_ref_id (revision : AtomRevision) : String :=
  let ref := s!"{revision.atom_id}@{revision.version}"
  if (atom_status_groups revision.family).any (fun (status, group) =>
      status == revision.status && group == .draft) then ref ++ "-draft" else ref

def atom_revision_filename (revision : AtomRevision) (suffix : String) : String :=
  atom_revision_ref_id revision ++ suffix ++ ".md"

private def status_group_rank : Atom.Header.Revision.StatusGroup → Nat
  | .draft => 0
  | .future => 1
  | .current => 2
  | .archived => 3

def atom_revision_status_move (family : AtomFamily) (edge : LifecycleTransition) : Bool :=
  let group := fun status => ((atom_status_groups family).find? (·.1 == status)).map Prod.snd
  match group edge.from_status, group edge.to_status with
  | some source, some target =>
      edge.from_status != edge.to_status &&
        (status_group_rank source < status_group_rank target || (source == .current && target == .current))
  | _, _ => false

def ticket_revision_kind (template : AtomTemplate) : Option TicketRevisionKind :=
  match ticket_role template with
  | some "Task" => some .task
  | some "Issue" => some .issue
  | some "Asset" => some .asset
  | _ => none

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  (status != "done" && status != "resolved") ||
    (template.bind ticket_revision_kind).any (fun kind => ticket_revision_status_applicable kind status)

def find_lifecycle_transition (lifecycle : LifecycleManifest) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let target ← to_status.or (lifecycle.default_draft_destination.filter fun _ =>
    from_status == lifecycle.initial_status)
  lifecycle.transitions.find? (fun edge => edge.from_status == from_status && edge.to_status == target)

def find_ticket_lifecycle_transition (kind : TicketRevisionKind) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition ticket_revision_lifecycle from_status to_status
  guard (ticket_revision_status_applicable kind edge.from_status &&
    ticket_revision_status_applicable kind edge.to_status)
  return edge

end Anechoic.Model
```
