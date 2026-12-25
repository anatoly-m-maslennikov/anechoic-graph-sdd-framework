---
Atom Family: SPEC
Atom ID: AN-S-5704
Concern:
  Subject: Source Code File
  Path: Carrier/Filesystem/File//Executable File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5704@1
  - AN-S-5704@2
  - AN-S-5704@3
State:
  Status: archived
  Version: 4
---

## Summary

Source Code File Model Manifest

## Meaning

A Source Code File carries code for an interpreter or compiler. Rust source uses this type.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5525
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def source_code_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Source Code File"⟩
  properties := []
  authority := "SSOT"

def source_code_file_parent : ModelRelationFact :=
  ⟨source_code_file.ref.name, is_narrower_than, executable_file.ref.name⟩
```
