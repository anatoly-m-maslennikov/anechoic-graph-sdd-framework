---
Atom Family: SPEC
Atom ID: AN-S-5779
Concern:
  Subject: has_state_reader
  Path: Graph/Relation///reads_state_owned_by
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5779@1
  - AN-S-5779@2
  - AN-S-5779@3
State:
  Status: archived
  Version: 4
---

## Summary

has_state_reader

## Meaning

`reads_state_owned_by <--> has_state_reader` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5809
import Anechoic.Atoms.AN_S_5823
def has_state_reader := counterpart_relation "has_state_reader" reads_state_owned_by
```
