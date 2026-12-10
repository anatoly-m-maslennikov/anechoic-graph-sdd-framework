---
Atom Family: SPEC
Atom ID: AN-S-5702
Concern:
  Subject: Project Folder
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
  - AN-S-5702@1
State:
  Status: archived
  Version: 2
---

## Summary

Graph/Node//Ephemeral//Session Context.Project Folder Manifest

## Meaning

Project Folder is the folder for the Project used by the session.

## Formal Manifest

```lean
namespace «Graph/Node//Ephemeral//Session Context»

def project_folder : PropertyManifest where
  property := ⟨"Project Folder"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Session ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
