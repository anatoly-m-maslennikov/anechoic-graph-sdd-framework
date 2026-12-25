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
  - AN-S-5477@5
  - AN-S-5477@4
  - AN-S-5477@3
  - AN-S-5477@1
  - AN-S-5477@2
State:
  Status: archived
  Version: 6
---

## Summary

Atom Revision Lifecycle Rules

## Meaning

Draft revisions are editable and Current Assets can also be edited.
Assets admit every Current Status. The Task branch determines when direct Archive checks descendants. Navigation labels have no effect.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_filename_code_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.lifecycle_manifest_ticket_revision_lifecycle_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

def atom_revision_editable (group : Atom.Header.Revision.StatusGroup) (is_asset : Bool) : Bool :=
  group == .draft || (is_asset && group == .current)

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  match kind with
  | .task => status != "resolved"
  | .issue => status != "done"
  | .asset => true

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
  let target ← to_status.or lifecycle.default_promotion_status
  lifecycle.transitions.find? (fun edge => edge.from_status == from_status &&
    edge.to_status == target && (to_status.isSome || edge.effect == .promote))

def find_ticket_lifecycle_transition (kind : TicketRevisionKind) (from_status : String)
    (to_status : Option String) (custom_ticket_statuses : List String := [])
    (descendants : Option (List ArchiveDescendant) := none) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition (ticket_revision_lifecycle_for custom_ticket_statuses) from_status to_status
  guard (ticket_revision_status_applicable kind edge.from_status &&
    ticket_revision_status_applicable kind edge.to_status)
  (check_ticket_direct_archive kind edge.to_status descendants).toOption
  return edge

end Anechoic.Model
```
