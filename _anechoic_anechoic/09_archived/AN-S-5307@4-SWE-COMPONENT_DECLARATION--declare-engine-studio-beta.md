---
atom_family: SPEC
atom_id: AN-S-5307
container:
  component: C00
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: archived
  version: 4
  updated_at: '2026-12-24T22:01:09Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5307@3
---
## Summary

Declare ENGINE_STUDIO_BETA

## Purpose

Run the Project workflow from source files to queryable data and lifecycle tools.

`ENGINE_STUDIO_BETA` is the Project's root Component for the Beta runtime. It
retains Component identity `C200`. Its runtime coordinates multiple child
processes; the Component is no longer a child of Engine Studio (`C14`).

## Formal Identity

```lean
import Lean

open Lean

def componentIdentity : Lean.Json := json% {
  "id": "C200",
  "name": "ENGINE_STUDIO_BETA",
  "parent": "C00",
  "parameters": {
    "order": {"ordered": false},
    "execution": "Multi-Process",
    "runtime_role": "Root Runtime"
  }
}

def componentPlacement : Lean.Json := json% {
  "component_id": "C200",
  "name": "ENGINE_STUDIO_BETA",
  "layer": 1,
  "viewpoint_whitelist": ["SWE"]
}
```

## Formal Access

```lean
import C200
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .programmaticBeta).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint

def componentAPI := activeComponentInventory .programmaticBeta
def admitted_api := activeEndpoints
```
