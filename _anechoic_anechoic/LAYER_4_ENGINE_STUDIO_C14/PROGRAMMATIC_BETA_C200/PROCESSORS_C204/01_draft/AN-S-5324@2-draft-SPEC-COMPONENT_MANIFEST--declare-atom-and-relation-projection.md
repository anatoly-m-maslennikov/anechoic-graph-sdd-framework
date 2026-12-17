---
atom_family: SPEC
atom_id: AN-S-5324
container:
  component: C204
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

Declare Atom and Relation Projection

## Purpose

Publish queryable Atoms, relations, and associated findings.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C217',
    layer=3,
    name='Atom and Relation Projection',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .atomProjection).contract.access

def componentAPI := admittedComponentInventory .atomProjection
```
