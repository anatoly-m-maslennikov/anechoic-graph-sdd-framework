---
Atom Family: SPEC
Atom ID: AN-S-5714
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5714@1
  - AN-S-5714@2
State:
  Status: archived
  Version: 3
---

## Summary

Specification Manifest Group Manifest

## Meaning

Structure Manifests define Components and API Endpoints.
Model Manifests define ontology entities and their rules.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5795
def spec_manifest_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Manifest", is_narrower_than, spec_atom_parent.source⟩

def structure_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Structure Manifest", is_narrower_than, spec_manifest_parent.source⟩

def model_manifest_parent : ModelRelationFact :=
  ⟨spec_manifest_parent.source ++ "//Model Manifest", is_narrower_than, spec_manifest_parent.source⟩

def entity_manifest_parent : ModelRelationFact :=
  ⟨model_manifest_parent.source ++ "//Entity Manifest", is_narrower_than, model_manifest_parent.source⟩

def property_pattern_manifest_parent : ModelRelationFact :=
  ⟨entity_manifest_parent.source ++ "//Property Pattern Manifest", is_narrower_than, entity_manifest_parent.source⟩

def property_manifest_template_parent : ModelRelationFact :=
  ⟨property_pattern_manifest_parent.source ++ "//Property Manifest", is_narrower_than, property_pattern_manifest_parent.source⟩
```
