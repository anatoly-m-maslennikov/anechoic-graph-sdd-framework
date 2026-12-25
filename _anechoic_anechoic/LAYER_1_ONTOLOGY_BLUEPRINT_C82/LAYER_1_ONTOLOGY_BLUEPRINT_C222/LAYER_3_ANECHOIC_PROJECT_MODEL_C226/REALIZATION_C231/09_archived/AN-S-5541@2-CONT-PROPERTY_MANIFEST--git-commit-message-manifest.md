---
Atom Family: SPEC
Atom ID: AN-S-5541
Concern:
  Subject: Message
  Path: Graph/Node//Artifact//Git Artifact//Git Commit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5541@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Commit.Message Manifest

## Meaning

Message carries the commit message.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Commit»

def message : PropertyManifest where
  property := ⟨"Message"⟩
  subject := .owned (.node git_commit.ref)
  after := some ⟨some git_commit.ref, ["Committed At"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Commit»
```
