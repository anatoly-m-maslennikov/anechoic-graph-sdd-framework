## Summary

Atom Revision Lifecycle Rules

## Meaning

Draft revisions are editable and Current Assets can also be edited.
Assets admit every Current Status. An Epic with an unfinished descendant Task cannot be archived directly.

## Formal Manifest

```lean
def atom_revision_editable (group : Atom.Header.State.StatusGroup) (is_asset : Bool) : Bool :=
  group == .draft || (is_asset && group == .current)

inductive TicketRevisionKind where
  | task | issue | asset
  deriving DecidableEq

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  match kind with
  | .task => status != "resolved"
  | .issue => status != "done"
  | .asset => true

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  if status != "done" && status != "resolved" then true
  else template.any fun selected =>
    if selected.ref.name.startsWith (ticket_asset_parent.source ++ "//") then
      ticket_revision_status_applicable .asset status
    else if selected.parent.name == ticket_issue_parent.source then
      ticket_revision_status_applicable .issue status
    else (selected.ref == task_template.ref || selected.ref == epic_template.ref) &&
      ticket_revision_status_applicable .task status

def epic_direct_archive_admitted (live_descendant_task_statuses : List String) : Bool :=
  live_descendant_task_statuses.all fun status => status == "done" || status == "canceled"

def find_lifecycle_transition (lifecycle : LifecycleManifest) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let target ← to_status.or lifecycle.default_promotion_status
  lifecycle.transitions.find? (fun edge => edge.from_status == from_status &&
    edge.to_status == target && (to_status.isSome || edge.effect == .promote))

def find_ticket_lifecycle_transition (kind : TicketRevisionKind) (from_status : String)
    (to_status : Option String) (custom_ticket_statuses : List String := []) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition (ticket_revision_lifecycle_for custom_ticket_statuses) from_status to_status
  if ticket_revision_status_applicable kind edge.from_status &&
      ticket_revision_status_applicable kind edge.to_status then some edge else none
```
