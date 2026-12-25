---
Atom Family: SPEC
Atom ID: AN-S-5762
Concern:
  Subject: consumes_events_published_by
  Path: Graph/Relation///publishes_events_consumed_by
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5762@1
State:
  Status: archived
  Version: 2
---

## Summary

consumes_events_published_by

## Meaning

`publishes_events_consumed_by <--> consumes_events_published_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def consumes_events_published_by := counterpart_relation "consumes_events_published_by" publishes_events_consumed_by
```
