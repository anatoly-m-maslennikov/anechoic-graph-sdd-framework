---
Atom Family: SPEC
Atom ID: AN-S-5750
Concern:
  Subject: Form
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5750@1
  - AN-S-5750@2
  - AN-S-5750@3
State:
  Status: archived
  Version: 4
---

## Summary

Form Property Manifest

## Meaning

Form distinguishes a class, function, or method.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5751
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

def form : PropertyManifest where
  property := ⟨"Form"⟩
  subject := .owned (.node unit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["class", "function", "method"])
  }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»
```
