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
  viewpoint: DOM/CONT
state:
  status: active
  version: 4
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Agentic Package

## Semantics

An Agentic Package is a subtype of Asset Package. It applies when a folder
in the Asset Package's Project-relative path has a name that ends in
`__agentic`. The marked folder and its descendant Asset Packages use
this subtype.

A folder whose name ends in `__agentic` must contain zero executable files
in the folder and all descendants.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(AgenticPackage, AssetPackage)
```
