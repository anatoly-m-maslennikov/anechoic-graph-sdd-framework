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
  - AN-S-5488@6
  - AN-S-5488@5
  - AN-S-5488@4
  - AN-S-5488@3
  - AN-S-5488@1
  - AN-S-5488@2
State:
  Status: active
  Version: 7
---

## Summary

Base Status Values Manifest

## Meaning

Every Atom family receives the base Draft and Archived statuses.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_status_group_manifest
namespace Anechoic.Model

-- AN-S-2125@13
def base_atom_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("draft", .editing), ("archived", .archived)]

end Anechoic.Model
```
