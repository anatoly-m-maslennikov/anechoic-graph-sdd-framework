---
Atom Family: SPEC
Atom ID: AN-S-5518
Concern:
  Subject: Derived Relation Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Model
    Manifest//Entity Manifest//Relation Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5518@1
  - AN-S-5518@2
  - AN-S-5518@3
State:
  Status: archived
  Version: 4
---

## Summary

Derived Relation Manifest

## Meaning

A Derived Relation Manifest declares a computed Relation or the reverse of an existing Relation.
The declaration supplies its endpoint pairs and derivation.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
def derived_relation_manifest_parent : ModelRelationFact :=
  let parent := entity_manifest_parent.source ++ "//Relation Manifest"
  ⟨parent ++ "//Derived Relation Manifest", is_narrower_than, parent⟩

def relation_manifest_template_id (relation : Relation) : String :=
  if relation.authority == "Derived" then "derived_relation_manifest"
  else "relation_manifest"
```
