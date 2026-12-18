---
atom_family: SPEC
atom_id: AN-S-5318
container:
  component: C203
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

Declare ANECHOIC Loader

## Purpose

Stage ANECHOIC source with schema-agnostic format parsing.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C211',
    parent='C203',
    order={"ordered": True, "number": 3},
    name='ANECHOIC Loader',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .anechoicLoader).contract.access

def componentAPI := admittedComponentInventory .anechoicLoader
```
