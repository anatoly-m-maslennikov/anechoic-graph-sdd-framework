---
atom_family: SPEC
atom_id: AN-S-5313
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

Declare API Backend

## Purpose

Serve the public Project and Tool API and package its OpenAPI export.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C206',
    layer=2,
    name='API Backend',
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

def componentBoundaries := (manifest .apiBackend).allow
```

## Component Contract

Stage 1 serves the two Atom Revision Lifecycle Tools. C206 reads Project
readiness from C201 and forwards the selected owner result. Its health
Endpoint reports Backend transport liveness.

```lean
import C206

open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

def componentAPI := componentInventory .apiBackend
def stage1Endpoints : List (Api.ApcContract backend_access) :=
  [backend_catalog_contract.toApcContract, backend_invoke_contract.toApcContract,
   backend_health_contract.toApcContract]
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .apiBackend).solution
```

### Startup

Engine Runtime launches API Backend after launching the ANECHOIC Loaders.
Backend serves its existing HTTP Endpoints and answers `GET /health`.

## Exact Spec references

- [AN-S-5370@2-draft](../API_BACKEND_C206/01_draft/AN-S-5370@2-draft-SPEC-ENTRY_MANIFEST--tool-catalog.md) · tool_catalog
- [AN-S-5371@2-draft](../API_BACKEND_C206/01_draft/AN-S-5371@2-draft-SPEC-ENTRY_MANIFEST--invoke-tool.md) · invoke_tool
- [AN-S-5372@2-draft](../API_BACKEND_C206/01_draft/AN-S-5372@2-draft-SPEC-ENTRY_MANIFEST--project-selection.md) · project_selection
- [AN-S-5373@2-draft](../API_BACKEND_C206/01_draft/AN-S-5373@2-draft-SPEC-ENTRY_MANIFEST--health.md) · health
- [AN-S-5374@2-draft](../API_BACKEND_C206/01_draft/AN-S-5374@2-draft-SPEC-ENTRY_MANIFEST--discover-tool-metadata.md) · discover_tool_metadata
- [AN-S-5375@2-draft](../API_BACKEND_C206/01_draft/AN-S-5375@2-draft-SPEC-ENTRY_MANIFEST--export-openapi.md) · export_openapi
- [AN-S-5376@2-draft](../API_BACKEND_C206/01_draft/AN-S-5376@2-draft-SPEC-ENTRY_MANIFEST--route-workbench.md) · route_workbench
- [AN-S-5328@2-draft](../API_BACKEND_C206/01_draft/AN-S-5328@2-draft-SPEC-COMPONENT_MANIFEST--declare-iwe-console-services.md) · IWE Console Services
