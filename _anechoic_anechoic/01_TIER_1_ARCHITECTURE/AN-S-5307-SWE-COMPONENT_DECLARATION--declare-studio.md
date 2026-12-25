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
  status: active
  version: 6
  updated_at: '2026-12-25T07:42:04Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5307@5
---
## Summary

Declare ENGINE_STUDIO

## Purpose

Run the Project workflow from source files to queryable data and lifecycle tools.

`ENGINE_STUDIO` is the Project's root Component for the Studio runtime. It
retains Component identity `C200`. Its runtime coordinates multiple child
processes; the Component is no longer a child of Engine Studio (`C14`).

## Formal Identity

```lean
import Lean

open Lean

def componentIdentity : Lean.Json := json% {
  "id": "C200",
  "name": "ENGINE_STUDIO",
  "parent": "C00",
  "parameters": {
    "order": {"ordered": false},
    "execution": "Multi-Process",
    "runtime_role": "Root Runtime"
  }
}

def componentPlacement : Lean.Json := json% {
  "component_id": "C200",
  "name": "ENGINE_STUDIO",
  "layer": 4,
  "viewpoint_whitelist": ["SWE"]
}
```

## Formal Access

```lean
import C200
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .studio).contract.access
```

## Formal Contract

```lean
open Anechoic.Programmatic.Endpoint

def componentAPI := activeComponentInventory .studio
def admitted_api := activeEndpoints
```
