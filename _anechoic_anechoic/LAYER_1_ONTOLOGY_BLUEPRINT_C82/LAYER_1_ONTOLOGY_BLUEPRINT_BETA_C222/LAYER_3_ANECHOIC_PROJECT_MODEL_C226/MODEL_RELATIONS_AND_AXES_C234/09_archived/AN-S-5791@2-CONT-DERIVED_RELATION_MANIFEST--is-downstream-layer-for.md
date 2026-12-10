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
State:
  Status: archived
  Version: 2
---

## Summary

is_downstream_layer_for

## Meaning

`is_upstream_layer_for <--> is_downstream_layer_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_downstream_layer_for := counterpart_relation "is_downstream_layer_for" is_upstream_layer_for
```
