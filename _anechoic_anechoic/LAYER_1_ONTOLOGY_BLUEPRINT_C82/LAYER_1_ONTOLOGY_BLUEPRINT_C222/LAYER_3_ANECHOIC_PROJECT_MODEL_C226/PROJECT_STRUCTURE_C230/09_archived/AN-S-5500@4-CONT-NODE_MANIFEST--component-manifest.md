---
Atom Family: SPEC
Atom ID: AN-S-5500
Concern:
  Subject: Component
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5500@1
  - AN-S-5500@2
  - AN-S-5500@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Manifest

## Meaning

A Component has identity, a direct Parent, Parameters, and Relations.
Its Relations link to Active Spec sections and owned API Endpoints.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5797
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def component : Node where
  ref := ⟨"Component"⟩
  properties := ["ID", "Name", "Parent", "Parameters", "Relations"]
  authority := "SSOT"

def component_parent : ModelRelationFact :=
  ⟨component.ref.name, is_narrower_than, node_parent.source⟩

def component_property_relations : List ModelRelationFact :=
  component.properties.map fun name =>
    ⟨name, is_property_of, component.ref.name⟩
```
