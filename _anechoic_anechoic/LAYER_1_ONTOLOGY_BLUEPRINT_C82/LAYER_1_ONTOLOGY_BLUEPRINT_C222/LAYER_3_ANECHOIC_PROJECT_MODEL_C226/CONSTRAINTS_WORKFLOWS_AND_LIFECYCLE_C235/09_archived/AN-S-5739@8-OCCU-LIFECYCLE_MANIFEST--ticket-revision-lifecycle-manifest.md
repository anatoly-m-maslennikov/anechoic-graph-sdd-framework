---
Atom Family: SPEC
Atom ID: AN-S-5739
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5739@7
  - AN-S-5739@6
  - AN-S-5739@5
  - AN-S-5739@4
  - AN-S-5739@1
  - AN-S-5739@2
  - AN-S-5739@3
State:
  Status: archived
  Version: 8
---

## Summary

Ticket Revision Lifecycle Manifest

## Meaning

Ticket revisions start in Draft. The default destination from Draft is In Queue.
They can move between applicable Current statuses, including reopening from Complete.
Direct Archive ends the lifecycle even when there is no successor.
Follow is_parent_of from the selected Task through every descendant Atom, including non-Task Atoms. Every live descendant Task must be Done or Canceled.
Use the same Current group for Ticket transitions and uniqueness.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_status_instance_constraint_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_manifest_lifecycle_manifest_base_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_ticket_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

inductive TicketRevisionKind where
  | task | issue | asset
  deriving DecidableEq

inductive ArchiveDescendant where
  | task (status : String) (children : List ArchiveDescendant)
  | other (children : List ArchiveDescendant)

def descendant_tasks_finished : List ArchiveDescendant → Bool
  | [] => true
  | .task status children :: siblings =>
    (status == "done" || status == "canceled" || status == "archived") &&
      descendant_tasks_finished children && descendant_tasks_finished siblings
  | .other children :: siblings => descendant_tasks_finished children && descendant_tasks_finished siblings

def check_ticket_direct_archive (kind : TicketRevisionKind) (destination : String)
    (descendants : Option (List ArchiveDescendant)) : Except String Unit := do
  if kind == .task && destination == "archived" then
    let some children := descendants | throw "Task Archive requires the complete descendant tree"
    unless descendant_tasks_finished children do
      throw "Task Archive requires every live descendant Task to be Done or Canceled"

def ticket_revision_lifecycle : LifecycleManifest where
  subject := ticket_atom_parent.source
  statuses := allowed_atom_statuses .ticket
  initial_status := "draft"
  default_draft_destination := some "in_queue"
  transitions :=
    let current := current_ticket_statuses
    (current.map fun target => { from_status := "draft", to_status := target, archive_replaced_revisions := true }) ++
      (current.flatMap fun source =>
        (current.filter (· != source)).map fun target => { from_status := source, to_status := target }) ++
      (("draft" :: current).map fun source => { from_status := source, to_status := "archived" })

end Anechoic.Model
```
