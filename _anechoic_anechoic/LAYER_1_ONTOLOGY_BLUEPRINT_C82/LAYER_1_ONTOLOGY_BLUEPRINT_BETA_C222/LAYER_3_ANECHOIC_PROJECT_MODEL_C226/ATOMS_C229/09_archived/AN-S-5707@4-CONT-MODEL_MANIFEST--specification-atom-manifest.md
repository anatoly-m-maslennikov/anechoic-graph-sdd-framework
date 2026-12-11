---
Atom Family: SPEC
Atom ID: AN-S-5707
Concern:
  Subject: Specification
  Path: Atom
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5707@1
  - AN-S-5707@2
  - AN-S-5707@3
State:
  Status: archived
  Version: 4
---

## Summary

Specification Atom Manifest

## Meaning

A Specification is the Spec family of Atom.
Its family value selects Spec status rules.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def spec_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification", is_narrower_than, atom.ref.name⟩

def spec_atom_family : NodeRef × AtomFamily :=
  (⟨spec_atom_parent.source⟩, .spec)
```
