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
  - AN-S-5739@8
  - AN-S-5739@7
  - AN-S-5739@6
  - AN-S-5739@5
  - AN-S-5739@4
  - AN-S-5739@1
  - AN-S-5739@2
  - AN-S-5739@3
State:
  Status: archived
  Version: 9
---

## Summary

Ticket Revision Lifecycle Manifest

## Meaning

Ticket revisions start in Draft. The default destination from Draft is In Queue.
They can move between applicable Current statuses, including reopening from Complete.
Direct Archive ends the lifecycle even when there is no successor.
A Task can move to Archived while its descendants are unfinished. The move leaves their statuses unchanged.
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
