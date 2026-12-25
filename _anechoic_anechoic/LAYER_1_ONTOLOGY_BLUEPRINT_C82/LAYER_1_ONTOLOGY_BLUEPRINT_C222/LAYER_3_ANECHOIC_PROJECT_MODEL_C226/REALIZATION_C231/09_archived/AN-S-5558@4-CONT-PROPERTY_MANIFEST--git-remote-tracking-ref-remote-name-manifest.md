---
Atom Family: SPEC
Atom ID: AN-S-5558
Concern:
  Subject: Remote Name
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
  - AN-S-5558@1
  - AN-S-5558@2
  - AN-S-5558@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Remote-tracking Ref.Remote Name Manifest

## Meaning

Remote Name identifies the configured remote.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5556
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»

def remote_name : PropertyManifest where
  property := ⟨"Remote Name"⟩
  subject := .owned (.node git_remote_tracking_ref.ref)
  after := some ⟨some git_remote_tracking_ref.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Remote-tracking Ref»
```
