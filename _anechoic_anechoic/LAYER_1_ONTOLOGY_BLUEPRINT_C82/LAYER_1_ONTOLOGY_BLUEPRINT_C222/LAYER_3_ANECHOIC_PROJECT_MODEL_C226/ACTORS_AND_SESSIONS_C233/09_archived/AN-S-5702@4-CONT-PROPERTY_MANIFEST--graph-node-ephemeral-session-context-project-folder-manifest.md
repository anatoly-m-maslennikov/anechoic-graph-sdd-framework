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
  - AN-S-5702@2
  - AN-S-5702@3
State:
  Status: archived
  Version: 4
---

## Summary

Graph/Node//Ephemeral//Session Context.Project Folder Manifest

## Meaning

Project Folder is the folder for the Project used by the session.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5701
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Ephemeral//Session Context»

def project_folder : PropertyManifest where
  property := ⟨"Project Folder"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Session ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»
```
