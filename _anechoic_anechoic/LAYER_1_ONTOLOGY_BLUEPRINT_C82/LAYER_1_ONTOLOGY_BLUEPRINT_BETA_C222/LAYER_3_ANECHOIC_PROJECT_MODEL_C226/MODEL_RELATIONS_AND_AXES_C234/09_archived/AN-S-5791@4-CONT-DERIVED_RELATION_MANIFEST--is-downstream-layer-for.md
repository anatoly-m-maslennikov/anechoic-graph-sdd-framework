---
Atom Family: SPEC
Atom ID: AN-S-5791
Concern:
  Subject: is_downstream_layer_for
  Path: Graph/Relation///is_upstream_layer_for
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5791@1
  - AN-S-5791@2
  - AN-S-5791@3
State:
  Status: archived
  Version: 4
---

## Summary

is_downstream_layer_for

## Meaning

`is_upstream_layer_for <--> is_downstream_layer_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5806
import Anechoic.Atoms.AN_S_5823
def is_downstream_layer_for := counterpart_relation "is_downstream_layer_for" is_upstream_layer_for
```
