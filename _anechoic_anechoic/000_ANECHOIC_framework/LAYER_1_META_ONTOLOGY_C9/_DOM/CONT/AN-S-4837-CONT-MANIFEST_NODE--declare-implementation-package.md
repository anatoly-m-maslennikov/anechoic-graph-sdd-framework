---
atom_family: SPEC
atom_id: AN-S-4837
concern:
  subject: Implementation Package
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
  version: 6
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Declare Implementation Package

## Semantics

An Implementation Package is an Executable Package with no folder whose
name ends in `__tests` in its Project-relative folder path.

Each Implementation Package has exactly one direct executable entry file. Its stem ends in `__shared` or `__public`.

By default, a `__shared` entry is available to the parent and siblings of its Package. An ordered sibling may import it from a lower-layer provider. Apply explicit overrides from the applicable Manifests.

A `__public` entry is available to any importer.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

node(ImplementationPackage, ExecutablePackage)
```
