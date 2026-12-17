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

## Component Boundaries

```python
{}
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def componentBoundaries := (manifest .mcp).allow
```

## Component Contract

Stage 1 publishes the lifecycle catalog through MCP and forwards the
requested lifecycle tool. It binds the CodexHook Project folder and session
to one invocation. Its private health Endpoint serves Engine Runtime.

```lean
import C207

open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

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

## Exact Spec references

- [AN-S-5377@2-draft](../MCP_C207/01_draft/AN-S-5377@2-draft-SPEC-ENTRY_MANIFEST--mcp-list-tools.md) · mcp_list_tools
- [AN-S-5378@2-draft](../MCP_C207/01_draft/AN-S-5378@2-draft-SPEC-ENTRY_MANIFEST--mcp-call-tool.md) · mcp_call_tool
- [AN-S-5419@1-draft](../MCP_C207/01_draft/AN-S-5419@1-draft-SPEC-ENTRY_MANIFEST--health.md) · health
