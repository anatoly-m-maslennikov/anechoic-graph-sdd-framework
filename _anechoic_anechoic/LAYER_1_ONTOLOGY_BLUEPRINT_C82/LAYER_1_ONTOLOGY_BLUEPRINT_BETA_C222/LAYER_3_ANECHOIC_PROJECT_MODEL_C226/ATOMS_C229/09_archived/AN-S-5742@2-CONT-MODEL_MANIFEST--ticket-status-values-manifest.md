---
Atom Family: SPEC
Atom ID: AN-S-5742
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5742@1
State:
  Status: archived
  Version: 2
---

## Summary

Ticket Status Values Manifest

## Meaning

In Queue and In Work are Current Ticket stages.
Ticket outcomes also belong to Current.

## Formal Manifest

```lean
-- AN-S-4914@6
def ticket_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("in_queue", .current), ("in_work", .current), ("done", .current),
   ("canceled", .current), ("resolved", .current)]
```
