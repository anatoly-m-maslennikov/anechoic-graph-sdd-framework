---
Atom Family: SPEC
Atom ID: AN-S-5721
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5721@3
  - AN-S-5721@2
  - AN-S-5721@1
State:
  Status: archived
  Version: 4
---

## Summary

Status Group Manifest

## Meaning

A Status Group classifies a lifecycle state.
The group names are shared by the Atom families.

## Formal Manifest

```lean
namespace Anechoic.Model

-- AN-S-2125@13
namespace Atom.Header.Revision

inductive StatusGroup where
  | current | draft | archived | future
  deriving DecidableEq

end Atom.Header.Revision

end Anechoic.Model
```
