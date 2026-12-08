---
atom_family: SPEC
atom_id: AN-S-5240
concern:
  subject: Executable Package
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
  version: 1
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Executable Package

## Semantics

An Executable Package contains at least one executable file in its folder
or any descendant. Every Executable Package is either a Test Package or
an Implementation Package. Use its Project-relative folder path to
select the subtype.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(ExecutablePackage, Package)
```
