---
atom_family: SPEC
atom_id: AN-S-4838
concern:
  subject: Test Package
  path: "Model/Graph/Node//Artifact//SSOT//Realization/Structure/Package//Executable Package"
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 5
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Test Package

## Semantics

An Executable Package is a Test Package when at least one folder in its
Project-relative path has a name that ends in `__tests`. This rule applies
to the marked folder and all of its descendant folders. A Test Package
contains at least one executable file in its folder or descendants.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(TestPackage, ExecutablePackage)
```
