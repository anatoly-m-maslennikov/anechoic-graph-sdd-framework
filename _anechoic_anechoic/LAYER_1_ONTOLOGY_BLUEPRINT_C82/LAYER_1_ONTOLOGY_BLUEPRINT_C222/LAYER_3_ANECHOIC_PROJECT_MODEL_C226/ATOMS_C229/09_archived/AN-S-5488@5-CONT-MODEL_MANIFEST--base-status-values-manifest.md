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
  - AN-S-5488@4
  - AN-S-5488@3
  - AN-S-5488@1
  - AN-S-5488@2
State:
  Status: archived
  Version: 5
---

## Summary

Base Status Values Manifest

## Meaning

Every Atom family receives the base Draft and Archived statuses.
The base Model reserves certain names for Ticket extensions.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model

-- AN-S-2125@13
def base_atom_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("draft", .draft), ("archived", .archived)]

def reserved_custom_ticket_statuses : List String :=
  ["draft", "ready", "active", "archived", "in_progress", "complete"]

end Anechoic.Model
```
