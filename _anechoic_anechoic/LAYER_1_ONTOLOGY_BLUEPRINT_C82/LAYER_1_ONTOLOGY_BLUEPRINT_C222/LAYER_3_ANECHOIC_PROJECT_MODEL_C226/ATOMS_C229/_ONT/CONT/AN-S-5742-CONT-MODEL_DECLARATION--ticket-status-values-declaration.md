---
Atom Family: SPEC
Atom ID: AN-S-5742
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5742@6
  - AN-S-5742@5
  - AN-S-5742@4
  - AN-S-5742@3
  - AN-S-5742@1
  - AN-S-5742@2
State:
  Status: active
  Version: 7
---

## Summary

Ticket Status Values Declaration

## Meaning

In Queue and In Work belong to Open. Done, Canceled, and Resolved belong to Complete.
Both subgroups belong to Current. Tasks and Assets use Done, Issues use Resolved, and all three use Canceled.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_status_group_declaration
namespace Anechoic.Model

-- AN-S-4914@6
def ticket_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("in_queue", .open), ("in_work", .open), ("done", .complete), ("canceled", .complete),
    ("resolved", .complete)]

end Anechoic.Model
```
