---
atom_family: SPEC
atom_id: AN-S-5317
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

Declare File Adapter

## Purpose

Apply scoped RO and RW Project file grants.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C210',
    layer=2,
    name='File Adapter',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .fileAdapter).allow

def componentAPI := componentInventory .fileAdapter
```

## Solution

Engine Runtime can read and find the exact startup files supplied by its
configured inputs before Project admission. For Project files, resolve
the issued handle and canonical path against the caller's scoped grant.

Apply each admitted write after checking the expected file state and
payload. Confirm the effects from readback. Stop at the first failure
and return the verified effects from the completed mutations.
