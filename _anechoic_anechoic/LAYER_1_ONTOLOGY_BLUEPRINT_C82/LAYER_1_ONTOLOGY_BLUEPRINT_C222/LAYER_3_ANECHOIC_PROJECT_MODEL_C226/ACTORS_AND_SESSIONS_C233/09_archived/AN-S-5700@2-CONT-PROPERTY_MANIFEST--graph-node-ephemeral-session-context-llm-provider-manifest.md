---
Atom Family: SPEC
Atom ID: AN-S-5700
Concern:
  Subject: LLM Provider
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
  - AN-S-5700@1
State:
  Status: archived
  Version: 2
---

## Summary

Graph/Node//Ephemeral//Session Context.LLM Provider Manifest

## Meaning

LLM Provider names the provider used by the session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def llm_provider : PropertyManifest where
  property := ⟨"LLM Provider"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Project Folder"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
