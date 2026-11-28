---
atom_family: SPEC
atom_id: AN-S-4838
concern:
  subject: Test Package
  path: "Model/Graph/Node//Artifact//SSOT//Realization/Structure/Package//Realization Package"
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  lens: DOM/CONT
state:
  status: active
  version: 5
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Test Package

## Semantics

A Test Package is a Realization Package whose folder name ends in `__tests`. It contains at least one executable file in the folder or any descendant.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(TestPackage, RealizationPackage)
```
