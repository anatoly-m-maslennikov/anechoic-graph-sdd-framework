---
Atom Family: SPEC
Atom ID: AN-S-5759
Concern:
  Subject: blocks
  Path: Graph/Relation///IS_BLOCKED_BY
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5759@1
  - AN-S-5759@2
  - AN-S-5759@3
State:
  Status: archived
  Version: 4
---

## Summary

blocks

## Meaning

`IS_BLOCKED_BY <--> blocks` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5786
import Anechoic.Atoms.AN_S_5823
def blocks := counterpart_relation "blocks" is_blocked_by
```
