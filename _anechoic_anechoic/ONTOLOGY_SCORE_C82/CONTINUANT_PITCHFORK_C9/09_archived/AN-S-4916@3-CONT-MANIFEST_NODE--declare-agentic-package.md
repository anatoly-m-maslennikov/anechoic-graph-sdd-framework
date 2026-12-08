---
atom_family: SPEC
atom_id: AN-S-4916
concern:
  subject: Agentic Package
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
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Agentic Package

## Semantics

An Agentic Package folder name ends in `__agentic`. Its members are Prompts.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(AgenticPackage, Package)
```
