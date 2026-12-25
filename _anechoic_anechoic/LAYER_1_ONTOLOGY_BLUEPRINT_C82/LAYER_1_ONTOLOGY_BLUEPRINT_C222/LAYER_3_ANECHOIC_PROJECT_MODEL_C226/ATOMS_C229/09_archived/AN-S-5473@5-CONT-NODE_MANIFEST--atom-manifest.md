---
Atom Family: SPEC
Atom ID: AN-S-5473
Concern:
  Subject: Atom
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5473@4
  - AN-S-5473@1
  - AN-S-5473@2
  - AN-S-5473@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom Manifest

## Meaning

Header and Content are the two authored root Properties. Derived holds computed values.
The Atom takes its identity from Header.Identity.Atom ID.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content", "Derived"]
  authority := "SSOT"

def atom_parent : ModelRelationFact :=
  ⟨atom.ref.name, is_narrower_than, node_parent.source⟩

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Identity", "Atom ID"]⟩
```
