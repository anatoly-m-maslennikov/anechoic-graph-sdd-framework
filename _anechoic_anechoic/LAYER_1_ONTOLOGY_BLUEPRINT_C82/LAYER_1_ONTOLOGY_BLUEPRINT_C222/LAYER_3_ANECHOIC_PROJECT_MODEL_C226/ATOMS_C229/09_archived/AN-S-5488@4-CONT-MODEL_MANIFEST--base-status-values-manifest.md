---
Atom Family: SPEC
Atom ID: AN-S-5488
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5488@3
  - AN-S-5488@1
  - AN-S-5488@2
State:
  Status: archived
  Version: 4
---

## Summary

Base Status Values Manifest

## Meaning

Every Atom family receives the base Draft and Archived statuses.
The base Model reserves certain names for Ticket extensions.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5721
-- AN-S-2125@13
def base_atom_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("draft", .draft), ("archived", .archived)]

def reserved_custom_ticket_statuses : List String :=
  ["draft", "ready", "active", "archived", "in_progress", "complete"]
```
