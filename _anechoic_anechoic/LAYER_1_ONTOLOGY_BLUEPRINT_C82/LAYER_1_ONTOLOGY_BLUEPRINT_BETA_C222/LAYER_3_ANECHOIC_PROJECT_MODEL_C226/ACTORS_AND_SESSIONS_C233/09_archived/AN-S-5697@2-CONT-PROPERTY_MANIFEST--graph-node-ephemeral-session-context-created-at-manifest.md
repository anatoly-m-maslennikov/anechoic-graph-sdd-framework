---
Atom Family: SPEC
Atom ID: AN-S-5697
Concern:
  Subject: Created At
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
  - AN-S-5697@1
State:
  Status: archived
  Version: 2
---

## Summary

Graph/Node//Ephemeral//Session Context.Created At Manifest

## Meaning

Created At records when the session began.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def created_at : PropertyManifest where
  property := ⟨"Created At"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Harness"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Ephemeral//Session Context»
```
