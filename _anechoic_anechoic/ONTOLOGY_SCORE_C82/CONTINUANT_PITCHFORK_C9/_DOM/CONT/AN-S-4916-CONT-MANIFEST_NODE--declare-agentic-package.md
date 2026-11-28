---
atom_family: SPEC
atom_id: AN-S-4916
concern:
  subject: Agentic Package
  path: "Model/Graph/Node//Artifact//SSOT//Realization/Structure/Package//Asset Package"
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  lens: DOM/CONT
state:
  status: active
  version: 4
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Agentic Package

## Semantics

An Agentic Package is a subtype of Asset Package. Its folder name ends in `__agentic` and contains at least one direct Markdown file. It contains zero executable files across the folder and its descendants.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(AgenticPackage, AssetPackage)
```
