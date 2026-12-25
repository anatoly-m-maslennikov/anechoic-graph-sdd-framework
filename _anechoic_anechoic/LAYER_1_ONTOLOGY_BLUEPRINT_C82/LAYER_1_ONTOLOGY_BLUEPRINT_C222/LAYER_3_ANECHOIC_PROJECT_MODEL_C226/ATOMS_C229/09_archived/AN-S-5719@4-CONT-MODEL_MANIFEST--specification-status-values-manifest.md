---
Atom Family: SPEC
Atom ID: AN-S-5719
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5719@3
  - AN-S-5719@1
  - AN-S-5719@2
State:
  Status: archived
  Version: 4
---

## Summary

Specification Status Values Manifest

## Meaning

Ready is Future for a Specification.
Active is in Current.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5721
-- AN-S-4913@7
def specification_status_groups : List (String × Atom.Header.Revision.StatusGroup) :=
  [("ready", .future), ("active", .current)]
```
