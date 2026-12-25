---
Atom Family: SPEC
Atom ID: AN-S-5524
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5524@1
State:
  Status: archived
  Version: 2
---

## Summary

Event Record Storage Manifest

## Meaning

An Event Record is a Database Record in `events_records`.

## Formal Manifest

```lean
def event_record_storage : PatternManifest (NodeRef × String × String) where
  name := "Event Record storage"
  rules := [(event_record.ref, database_record_parent.source, "events_records")]
```
