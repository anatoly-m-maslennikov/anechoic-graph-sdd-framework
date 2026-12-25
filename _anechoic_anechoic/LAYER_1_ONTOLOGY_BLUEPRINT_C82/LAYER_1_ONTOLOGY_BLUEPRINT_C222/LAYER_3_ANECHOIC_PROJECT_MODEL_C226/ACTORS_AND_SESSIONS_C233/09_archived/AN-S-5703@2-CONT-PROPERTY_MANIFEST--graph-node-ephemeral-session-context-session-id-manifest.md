---
Atom Family: SPEC
Atom ID: AN-S-5703
Concern:
  Subject: Session ID
  Path: Graph/Node//Ephemeral//Session Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5703@1
State:
  Status: archived
  Version: 2
---

## Summary

Graph/Node//Ephemeral//Session Context.Session ID Manifest

## Meaning

Session ID identifies the live session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def session_id : PropertyManifest where
  property := ⟨"Session ID"⟩
  subject := .owned (.node session_context.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
