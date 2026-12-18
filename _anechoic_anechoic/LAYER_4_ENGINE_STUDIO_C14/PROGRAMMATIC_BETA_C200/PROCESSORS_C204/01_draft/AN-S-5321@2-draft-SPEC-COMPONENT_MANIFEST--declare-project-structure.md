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

Compile Project, Component, and API Endpoint identities against the
published Model and Templates. Publish them in `canon.mrt_project`,
`canon.mrt_components`, and `canon.mrt_endpoints`.

Read each direct parent Component ID from its formal Identity. Resolve the
parent to an admitted Component. Check agreement with the carrier header
when it also declares that parent. Refuse cyclic parent chains.

Report Identity validation findings as warnings. Skip invalid identities
and warn for each dependent Component or Endpoint that loses its parent
or owner. Publish the valid Structure. With no single usable Project,
publish empty identity sets and the warnings.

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
