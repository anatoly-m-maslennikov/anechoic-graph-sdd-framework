---
Atom Family: SPEC
Atom ID: AN-S-5517
Concern:
  Subject: Derived Property Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Model
    Manifest//Entity Manifest//Property Pattern Manifest//Property Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5517@1
  - AN-S-5517@2
  - AN-S-5517@3
State:
  Status: archived
  Version: 4
---

## Summary

Derived Property Manifest

## Meaning

A Derived Property Manifest declares a Property whose value authority is Derived.
The Property declaration supplies its direct owner, format, and cardinalities.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
def derived_property_manifest_parent : ModelRelationFact :=
  ⟨property_manifest_template_parent.source ++ "//Derived Property Manifest", is_narrower_than,
    property_manifest_template_parent.source⟩

def property_manifest_template_id (property : PropertyManifest) : String :=
  if property.value.authority == some "Derived" then "derived_property_manifest"
  else "property_manifest"
```
