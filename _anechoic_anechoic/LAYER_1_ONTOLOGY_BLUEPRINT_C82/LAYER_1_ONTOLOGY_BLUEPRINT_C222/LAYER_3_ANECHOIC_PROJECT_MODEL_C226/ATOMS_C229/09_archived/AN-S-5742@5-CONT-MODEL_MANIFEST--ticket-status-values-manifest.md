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
  - AN-S-5742@4
  - AN-S-5742@3
  - AN-S-5742@1
  - AN-S-5742@2
State:
  Status: archived
  Version: 5
---

## Summary

Ticket Status Values Manifest

## Meaning

In Queue and In Work are Current Ticket stages.
Ticket outcomes also belong to Current.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model

-- AN-S-4914@6
def ticket_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("in_queue", .current), ("in_work", .current), ("done", .current),
   ("canceled", .current), ("resolved", .current)]

end Anechoic.Model
```
