---
Atom Family: SPEC
Atom ID: AN-S-5516
Concern:
  Subject: Database Record
  Path: Carrier/Database
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Database Record Manifest

## Meaning

A Database Record represents one stored item.
The Database provides its storage and retrieval.

## Formal Manifest

```lean
def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩
```
