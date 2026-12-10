## Summary

Ticket Status Values Manifest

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
