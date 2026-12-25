---
Atom Family: SPEC
Atom ID: AN-S-5478
Concern:
  Subject: Atom Revision
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5478@1
  - AN-S-5478@2
  - AN-S-5478@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom Revision Manifest

## Meaning

An Atom Revision is one version of an Atom.
It uses the Atom’s Properties.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def atom_revision : Node where
  ref := ⟨atom.ref.name ++ "//Atom Revision"⟩
  properties := []
  authority := "SSOT"

def atom_revision_parent : ModelRelationFact :=
  ⟨atom_revision.ref.name, is_narrower_than, atom.ref.name⟩
```
