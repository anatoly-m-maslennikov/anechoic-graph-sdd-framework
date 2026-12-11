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
  - AN-S-5524@2
  - AN-S-5524@3
State:
  Status: archived
  Version: 4
---

## Summary

Event Record Storage Manifest

## Meaning

An Event Record is a Database Record in `events_records`.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5516
import Anechoic.Atoms.AN_S_5523
import Anechoic.Atoms.AN_S_5668
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def event_record_storage : PatternManifest (NodeRef × String × String) where
  name := "Event Record storage"
  rules := [(event_record.ref, database_record_parent.source, "events_records")]
```
