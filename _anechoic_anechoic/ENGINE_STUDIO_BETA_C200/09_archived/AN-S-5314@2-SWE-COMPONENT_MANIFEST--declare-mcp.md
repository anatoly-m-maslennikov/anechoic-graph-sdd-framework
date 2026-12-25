---
atom_family: SPEC
atom_id: AN-S-5314
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SWE
state:
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Declare MCP

## Purpose

Give agents access to the Studio's admitted tools through MCP.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C207"
  parent := "C200"
  name := "MCP"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

```lean
import C200
import C207

open FormalSpec Anechoic.Programmatic.Endpoint Anechoic.Programmatic.Endpoint.Stage1

def access := (Anechoic.Programmatic.manifest .mcp).contract.access

def componentAPI := activeComponentInventory .mcp
def stage1Endpoints (binding : Api.IpcBinding) : List (Api.ApcContract mcp_access) :=
  [mcp_catalog_contract.toApcContract, mcp_invoke_contract.toApcContract,
   (mcp_health_contract binding).toApcContract]
```
