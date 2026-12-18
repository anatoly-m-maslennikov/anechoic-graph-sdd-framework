---
atom_family: SPEC
atom_id: AN-S-5321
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

Declare Project Structure

## Purpose

Build Project Structure from active Identity sections. Resolve parents and
Endpoint owners, check declared parent agreement, and exclude cyclic links.
Skip invalid identities and their dependents with warnings. Publish empty
identity sets with warnings if there is no single usable Project.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C214',
    parent='C204',
    order={"ordered": True, "number": 3},
    name='Project Structure',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .projectStructure).contract.access

def componentAPI := admittedComponentInventory .projectStructure
```
