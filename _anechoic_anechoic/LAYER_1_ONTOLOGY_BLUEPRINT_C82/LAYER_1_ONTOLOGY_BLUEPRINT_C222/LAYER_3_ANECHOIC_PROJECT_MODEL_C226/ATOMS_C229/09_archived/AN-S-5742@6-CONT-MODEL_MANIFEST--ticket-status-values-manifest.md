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
  - AN-S-5742@5
  - AN-S-5742@4
  - AN-S-5742@3
  - AN-S-5742@1
  - AN-S-5742@2
State:
  Status: archived
  Version: 6
---

## Summary

Ticket Status Values Manifest

## Meaning

In Queue and In Work are Current Ticket statuses.
Done, Canceled, and Resolved form the Complete subgroup of Current.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model

-- AN-S-4914@6
def ticket_complete_statuses : List String := ["done", "canceled", "resolved"]

def ticket_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  (["in_queue", "in_work"] ++ ticket_complete_statuses).map (fun status => (status, .current))

end Anechoic.Model
```
