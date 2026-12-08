---
atom_family: SPEC
atom_id: AN-S-4838
concern:
  subject: Test Package
  path: Model/Graph/Node//Artifact//SSOT//Realization/Structure/Package
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 4
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Test Package

## Semantics

A Test Package folder name ends in `__tests`. Its members are tests.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(TestPackage, Package)
```
