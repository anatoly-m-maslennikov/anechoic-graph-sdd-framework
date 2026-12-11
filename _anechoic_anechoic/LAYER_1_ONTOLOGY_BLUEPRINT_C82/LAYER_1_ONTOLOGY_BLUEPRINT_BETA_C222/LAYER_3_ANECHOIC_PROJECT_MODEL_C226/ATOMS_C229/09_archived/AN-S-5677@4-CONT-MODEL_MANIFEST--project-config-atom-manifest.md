---
Atom Family: SPEC
Atom ID: AN-S-5677
Concern:
  Subject: Project Config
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
  - AN-S-5677@1
  - AN-S-5677@2
  - AN-S-5677@3
State:
  Status: archived
  Version: 4
---

## Summary

Project Config Atom Manifest

## Meaning

Project Config is the configuration family of Atom.
It inherits the Templates declared for it in the compiled Model.
A Template is optional unless the chosen subtype requires it.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def project_config_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", is_narrower_than, atom.ref.name⟩

def project_config_atom_family : NodeRef × AtomFamily :=
  (⟨project_config_atom_parent.source⟩, .project_config)
```
