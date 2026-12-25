---
Atom Family: SPEC
Atom ID: AN-S-5701
Concern:
  Subject: Session Context
  Path: Graph/Node//Ephemeral
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5701@1
  - AN-S-5701@2
  - AN-S-5701@3
State:
  Status: archived
  Version: 4
---

## Summary

Session Context Model Manifest

## Meaning

Session Context describes a live session. Its Properties are optional.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5519
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def session_context : Node where
  ref := ⟨ephemeral.ref.name ++ "//Session Context"⟩
  properties := ["Session ID", "Project Folder", "LLM Provider", "Harness", "Created At", "Last Updated"]
  authority := "SSOT"

def session_context_parent : ModelRelationFact :=
  ⟨session_context.ref.name, is_narrower_than, ephemeral.ref.name⟩
```
