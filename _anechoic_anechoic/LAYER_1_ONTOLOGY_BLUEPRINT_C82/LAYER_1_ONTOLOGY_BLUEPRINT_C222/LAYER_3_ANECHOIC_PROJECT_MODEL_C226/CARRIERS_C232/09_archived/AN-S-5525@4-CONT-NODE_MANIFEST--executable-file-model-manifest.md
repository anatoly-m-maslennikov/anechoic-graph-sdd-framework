---
Atom Family: SPEC
Atom ID: AN-S-5525
Concern:
  Subject: Executable File
  Path: Carrier/Filesystem/File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5525@1
  - AN-S-5525@2
  - AN-S-5525@3
State:
  Status: archived
  Version: 4
---

## Summary

Executable File Model Manifest

## Meaning

An Executable File carries executable code.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5526
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def executable_file : Node where
  ref := ⟨file_parent.source ++ "//Executable File"⟩
  properties := []
  authority := "SSOT"

def executable_file_parent : ModelRelationFact :=
  ⟨executable_file.ref.name, is_narrower_than, file_parent.source⟩
```
