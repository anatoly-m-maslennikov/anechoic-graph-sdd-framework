---
Atom Family: SPEC
Atom ID: AN-S-5428
Concern:
  Subject: Agentic Module
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5428@1
  - AN-S-5428@2
  - AN-S-5428@3
State:
  Status: archived
  Version: 4
---

## Summary

Agentic Module Model Manifest

## Meaning

An Agentic Module belongs to an Agentic Package. Its file carries executable code, or the Package has zero executable files.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5662
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def agentic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Agentic Module"⟩
  properties := []
  authority := "SSOT"

def agentic_module_parent : ModelRelationFact :=
  ⟨agentic_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
