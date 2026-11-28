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
  lens: DOM/CONT
state:
  status: active
  version: 4
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Asset Package

## Semantics

An Asset Package contains zero executable files in its folder and descendants. Its folder name ends in `__assets`, or follows the naming rule of a declared subtype. Its members are Assets carried by non-executable files.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(AssetPackage, Package)
```
