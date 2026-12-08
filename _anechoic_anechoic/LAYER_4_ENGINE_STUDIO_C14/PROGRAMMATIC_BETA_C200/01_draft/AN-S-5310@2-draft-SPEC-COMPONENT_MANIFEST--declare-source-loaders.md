---
atom_family: SPEC
atom_id: AN-S-5310
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

Declare Source Loaders

## Purpose

Keep staging current from the Engine Runtime’s one watcher for the Project.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C203',
    layer=2,
    name='Source Loaders',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```python
{}
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def componentBoundaries := (manifest .sourceLoaders).allow
```

## Component Contract

```lean
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def componentAPI := componentInventory .sourceLoaders
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .sourceLoaders).solution
```

## Exact Spec references

- [AN-S-5318@2-draft](../SOURCE_LOADERS_C203/01_draft/AN-S-5318@2-draft-SPEC-COMPONENT_MANIFEST--declare-anechoic-loader.md) · ANECHOIC Loader
- [AN-S-5319@2-draft](../SOURCE_LOADERS_C203/01_draft/AN-S-5319@2-draft-SPEC-COMPONENT_MANIFEST--declare-implementation-loader.md) · Implementation Loader
