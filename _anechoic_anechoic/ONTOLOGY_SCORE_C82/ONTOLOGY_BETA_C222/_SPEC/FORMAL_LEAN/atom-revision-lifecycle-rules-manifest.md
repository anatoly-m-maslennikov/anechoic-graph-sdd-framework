## Summary

Atom Revision Lifecycle Rules

## Meaning

Draft revisions are editable and Current Assets can also be edited.
Ticket outcome Statuses apply to their own kind.

## Formal Manifest

```lean
def atom_revision_editable (group : Atom.Header.State.StatusGroup) (is_asset : Bool) : Bool :=
  group == .draft || (is_asset && group == .current)

inductive TicketRevisionKind where
  | task | issue
  deriving DecidableEq

def ticket_revision_status_applicable (kind : TicketRevisionKind) (status : String) : Bool :=
  (status != "done" || kind == .task) && (status != "resolved" || kind == .issue)

def ticket_template_status_applicable (template : Option AtomTemplate) (status : String) : Bool :=
  if status != "done" && status != "resolved" then true
  else template.any fun selected =>
    if selected.parent.name == ticket_issue_parent.source then ticket_revision_status_applicable .issue status
    else (selected.ref == task_template.ref || selected.ref == epic_template.ref) &&
      ticket_revision_status_applicable .task status

def find_lifecycle_transition (lifecycle : LifecycleManifest) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let target ← to_status.or lifecycle.default_promotion_status
  lifecycle.transitions.find? (fun edge => edge.from_status == from_status &&
    edge.to_status == target && (to_status.isSome || edge.effect == .promote))

def find_ticket_lifecycle_transition (kind : TicketRevisionKind) (from_status : String)
    (to_status : Option String) : Option LifecycleTransition := do
  let edge ← find_lifecycle_transition ticket_revision_lifecycle from_status to_status
  if ticket_revision_status_applicable kind edge.from_status &&
      ticket_revision_status_applicable kind edge.to_status then some edge else none
```
