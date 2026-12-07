# Ticket Status Values Manifest

## Meaning

In Queue and Active are Current Ticket stages.
Ticket outcomes also belong to Current.

## Formal Manifest

```lean
-- AN-S-4914@6
def ticket_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("in_queue", .current), ("active", .current), ("done", .current),
   ("canceled", .current), ("resolved", .current), ("complete", .current)]
```

## Formal Validation

```lean
theorem ticket_status_groups_assign_each_status_once : (ticket_status_groups.map Prod.fst).Nodup := by decide
```

```lean
theorem ticket_queue_and_active_are_current :
    [("in_queue", Atom.Header.State.StatusGroup.current), ("active", .current)].all
      ticket_status_groups.contains = true := by decide
```
