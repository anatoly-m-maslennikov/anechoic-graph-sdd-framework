---
atom_family: SPEC
atom_id: AN-S-5322
container:
  component: C204
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T12:16:18.586416+00:00'
---

## Summary

Declare Architecture

## Purpose

Publish the checked Formal Spec against the committed Model and Structure.
Skip rejected declarations and dependent callers with warnings. The
published set can be empty.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C215',
    parent='C204',
    order={"ordered": True, "number": 3},
    name='Architecture',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .architecture).contract.access

def componentAPI := admittedComponentInventory .architecture
```
