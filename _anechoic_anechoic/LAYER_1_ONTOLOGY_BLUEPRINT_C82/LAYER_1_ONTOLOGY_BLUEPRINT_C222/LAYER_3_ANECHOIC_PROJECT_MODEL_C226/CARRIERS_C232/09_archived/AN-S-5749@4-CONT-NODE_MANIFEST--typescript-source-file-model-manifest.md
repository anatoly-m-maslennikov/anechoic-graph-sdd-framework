---
Atom Family: SPEC
Atom ID: AN-S-5749
Concern:
  Subject: TypeScript Source File
  Path: Carrier/Filesystem/File//Executable File//Source Code File
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5749@1
  - AN-S-5749@2
  - AN-S-5749@3
State:
  Status: archived
  Version: 4
---

## Summary

TypeScript Source File Model Manifest

## Meaning

A TypeScript Source File carries TypeScript source code.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5704
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def typescript_source_file : Node where
  ref := ⟨source_code_file.ref.name ++ "//TypeScript Source File"⟩
  properties := []
  authority := "SSOT"

def typescript_source_file_parent : ModelRelationFact :=
  ⟨typescript_source_file.ref.name, is_narrower_than, source_code_file.ref.name⟩
```
