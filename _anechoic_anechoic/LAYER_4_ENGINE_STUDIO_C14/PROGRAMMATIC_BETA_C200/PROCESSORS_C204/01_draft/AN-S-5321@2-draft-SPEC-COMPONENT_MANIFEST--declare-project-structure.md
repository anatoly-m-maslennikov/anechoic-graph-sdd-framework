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

Report Identity validation findings as warnings. Skip invalid identities
and warn for each dependent Component or Endpoint that loses its parent
or owner. Publish the valid Structure. With no single usable Project,
publish empty identity sets and the warnings.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C214',
    layer=3,
    name='Project Structure',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .projectStructure).allow

def componentAPI := admittedComponentInventory .projectStructure
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .projectStructure).solution
```

### Startup

The Runtime Structure trigger starts `compileStructure`. A one-shot worker
reads the committed Model and Component identities, then returns the build outcome.
