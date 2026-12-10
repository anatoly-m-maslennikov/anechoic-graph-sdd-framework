## Summary

Ticket Revision Lifecycle Manifest

## Meaning

Ticket revisions enter Current from Draft and can move between applicable Current Statuses.
Direct Archive ends the lifecycle even when there is no successor.
Use the same Current group for Ticket transitions and uniqueness.

## Formal Manifest

```lean
def ticket_revision_lifecycle_for (custom_ticket_statuses : List String) : LifecycleManifest where
  subject := ticket_atom_family.1.name
  statuses := allowed_atom_statuses .ticket custom_ticket_statuses
  initial_status := "draft"
  default_promotion_status := some "in_queue"
  transitions :=
    let current := current_ticket_statuses custom_ticket_statuses
    (current.map fun target => ⟨"draft", target, .promote, false⟩) ++
      (current.flatMap fun source =>
        (current.filter (· != source)).map fun target => ⟨source, target, .change_status, false⟩) ++
      (("draft" :: current).map fun source => ⟨source, "archived", .change_status, false⟩)

def ticket_revision_lifecycle : LifecycleManifest :=
  ticket_revision_lifecycle_for []
```
