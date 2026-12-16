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

Compile Access, API Contracts, and Solutions against the published
Model and Structure. Publish `canon.mrt_formal_spec`, the source
for the To-Be graph.

Report rejected declarations as warnings. Skip the affected Endpoint
Specs and the Specs whose declared calls require a skipped Endpoint.
Publish the checked subset, which can be empty.
Reject a malformed build request as `invalid_input` (HTTP 400).
Report compiler and database failures as `internal_error` (HTTP 500).

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C215',
    layer=3,
    name='Architecture',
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

def componentBoundaries := (manifest .architecture).allow
```

## Component Contract

```lean
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def componentAPI := admittedComponentInventory .architecture
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .architecture).solution
```

### Startup

The Runtime Architecture trigger starts `publishToBeGraph`. A one-shot worker
uses the committed Model and Structure and returns the graph publication outcome.

## Exact Spec references

- [AN-S-5361@2-draft](../ARCHITECTURE_C215/01_draft/AN-S-5361@2-draft-SPEC-ENTRY_MANIFEST--publishtobegraph.md) · publishToBeGraph
