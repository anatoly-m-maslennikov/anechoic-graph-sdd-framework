---
Atom Family: SPEC
Atom ID: AN-S-5490
Concern:
  Subject: Compiled Binary File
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
  - AN-S-5490@1
  - AN-S-5490@2
  - AN-S-5490@3
State:
  Status: archived
  Version: 4
---

## Summary

Compiled Binary File Model Manifest

## Meaning

A Compiled Binary File carries compiled code for execution, loading, or linking. A Rust build can produce this type.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5525
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def compiled_binary_file : Node where
  ref := ⟨executable_file.ref.name ++ "//Compiled Binary File"⟩
  properties := []
  authority := "SSOT"

def compiled_binary_file_parent : ModelRelationFact :=
  ⟨compiled_binary_file.ref.name, is_narrower_than, executable_file.ref.name⟩
```
