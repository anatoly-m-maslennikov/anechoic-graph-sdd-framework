# Base Status Values Manifest

## Meaning

Every Atom family receives the base Draft and Archived statuses.
The base Model reserves certain names for Ticket extensions.

## Formal Manifest

```lean
-- AN-S-2125@13
def base_atom_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("draft", .draft), ("archived", .archived)]

def reserved_custom_ticket_statuses : List String :=
  ["draft", "ready", "active", "archived", "in_progress"]
```

## Formal Validation

```lean
theorem base_atom_status_groups_assign_each_status_once : (base_atom_status_groups.map Prod.fst).Nodup := by decide
```

```lean
theorem base_statuses_exhaust_base_groups :
    base_atom_status_groups = [("draft", .draft), ("archived", .archived)] := rfl
```
