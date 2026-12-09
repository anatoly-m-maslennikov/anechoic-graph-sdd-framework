## Summary

Ticket Revision Lifecycle Manifest

## Meaning

Task and Issue revisions enter Current from Draft.
They can move between applicable Current Statuses.

## Formal Manifest

```lean
def ticket_revision_lifecycle : LifecycleManifest where
  subject := ticket_atom_family.1.name
  statuses := allowed_atom_statuses .ticket
  initial_status := "draft"
  default_promotion_status := some "in_queue"
  transitions :=
    let current := (ticket_status_groups.filter (fun entry => entry.2 == .current)).map Prod.fst
    (current.map fun target => ⟨"draft", target, .promote, false⟩) ++
      (current.flatMap fun source =>
        (current.filter (· != source)).map fun target => ⟨source, target, .change_status, false⟩)
```
