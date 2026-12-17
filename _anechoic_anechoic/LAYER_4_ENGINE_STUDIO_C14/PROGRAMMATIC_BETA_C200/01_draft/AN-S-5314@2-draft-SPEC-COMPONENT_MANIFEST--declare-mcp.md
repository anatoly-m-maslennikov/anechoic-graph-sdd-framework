---
atom_family: SPEC
atom_id: AN-S-5314
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---
## Summary

Declare MCP

## Purpose

Present API Backend operations to agents and report MCP transport readiness.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C207',
    layer=2,
    name='MCP',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

Stage 1 publishes the lifecycle catalog through MCP and forwards the
requested lifecycle tool. It binds the CodexHook Project folder and session
to one invocation. Its private health Endpoint serves Engine Runtime.

```lean
import C207

open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

def access := (Anechoic.Programmatic.manifest .mcp).allow

def componentAPI := componentInventory .mcp
def stage1Endpoints (binding : Api.IpcBinding) : List (Api.ApcContract mcp_access) :=
  [mcp_catalog_contract.toApcContract, mcp_invoke_contract.toApcContract,
   (mcp_health_contract binding).toApcContract]
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .mcp).solution
```

### Startup

Engine Runtime launches MCP after API Backend is ready. MCP uses Backend HTTP
for Tool calls and reports its own readiness through the private `health` Endpoint.
