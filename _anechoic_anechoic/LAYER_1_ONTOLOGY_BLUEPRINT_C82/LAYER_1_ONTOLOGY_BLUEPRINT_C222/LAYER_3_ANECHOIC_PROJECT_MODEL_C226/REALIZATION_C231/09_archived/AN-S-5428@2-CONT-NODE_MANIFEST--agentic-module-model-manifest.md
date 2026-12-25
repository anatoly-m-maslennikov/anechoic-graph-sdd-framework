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
State:
  Status: archived
  Version: 2
---

## Summary

Agentic Module Model Manifest

## Meaning

An Agentic Module belongs to an Agentic Package. Its file carries executable code, or the Package has zero executable files.

## Formal Manifest

```lean
def agentic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Agentic Module"⟩
  properties := []
  authority := "SSOT"

def agentic_module_parent : ModelRelationFact :=
  ⟨agentic_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
