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
  - AN-S-5477@3
  - AN-S-5477@1
  - AN-S-5477@2
State:
  Status: archived
  Version: 4
---

## Summary

Atom Revision Lifecycle Rules

## Meaning

Draft revisions are editable and Current Assets can also be edited.
Assets admit every Current Status. The Task branch determines when direct Archive checks descendants. Navigation labels have no effect.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5653
import Anechoic.Atoms.AN_S_5721
import Anechoic.Atoms.AN_S_5733
import Anechoic.Atoms.AN_S_5739
def atom_revision_editable (group : Atom.Header.Revision.StatusGroup) (is_asset : Bool) : Bool :=
  group == .draft || (is_asset && group == .current)

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  match kind with
  | .task => status != "resolved"
  | .issue => status != "done"
  | .asset => true

def ticket_revision_kind (template : AtomTemplate) : Option TicketRevisionKind :=
  match ticket_filename_code template with
  | some "T" => some .task
  | some "I" => some .issue
  | some "A" => some .asset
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
```
