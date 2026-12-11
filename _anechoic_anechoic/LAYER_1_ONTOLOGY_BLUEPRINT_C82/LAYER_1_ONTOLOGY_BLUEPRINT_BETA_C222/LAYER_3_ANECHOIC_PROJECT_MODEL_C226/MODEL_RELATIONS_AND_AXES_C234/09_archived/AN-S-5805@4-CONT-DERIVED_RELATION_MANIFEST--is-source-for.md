---
Atom Family: SPEC
Atom ID: AN-S-5805
Concern:
  Subject: is_source_for
  Path: Graph/Relation///is_derived_from
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5805@1
  - AN-S-5805@2
  - AN-S-5805@3
State:
  Status: archived
  Version: 4
---

## Summary

is_source_for

## Meaning

`is_derived_from <--> is_source_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5790
import Anechoic.Atoms.AN_S_5823
def is_source_for := counterpart_relation "is_source_for" is_derived_from
```
