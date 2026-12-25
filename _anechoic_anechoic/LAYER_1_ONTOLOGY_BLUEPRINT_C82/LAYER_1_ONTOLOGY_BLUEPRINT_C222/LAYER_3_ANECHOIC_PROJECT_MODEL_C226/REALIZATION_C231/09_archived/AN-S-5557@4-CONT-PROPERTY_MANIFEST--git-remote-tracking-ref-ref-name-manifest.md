---
Atom Family: SPEC
Atom ID: AN-S-5557
Concern:
  Subject: Ref Name
  Path: Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5557@1
  - AN-S-5557@2
  - AN-S-5557@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Remote-tracking Ref.Ref Name Manifest

## Meaning

Ref Name is the full local remote-tracking ref name.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5556
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def ref_name : PropertyManifest where
  property := ⟨"Ref Name"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Remote Name"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»
```
