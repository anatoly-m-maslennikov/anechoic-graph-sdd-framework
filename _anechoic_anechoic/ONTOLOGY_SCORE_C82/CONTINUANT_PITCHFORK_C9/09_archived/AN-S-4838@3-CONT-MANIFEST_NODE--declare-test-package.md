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
  version: 3
  updated_at: "2026-11-26T17:13:49.252976+00:00"
---

## Summary

Declare Test Package

## Semantics

A Test Package folder name ends in `__tests`. Its members are tests.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Package

class TestPackage(Package):
    pass
```
