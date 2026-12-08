---
atom_family: SPEC
atom_id: AN-S-4917
concern:
  subject: Asset Package
  path: Model/Graph/Node//Artifact//SSOT//Realization/Structure/Package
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

Declare Asset Package

## Semantics

An Asset Package contains zero executable files in its folder and
descendants. An ordinary Asset Package may use an unmarked folder name
or a name that ends in `__assets`. Apply the Agentic Package rule to paths
with an `__agentic` folder. The members are Assets carried by
non-executable files.

A folder whose name ends in `__assets` must contain zero executable files
in the folder and all descendants.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(AssetPackage, Package)
```
