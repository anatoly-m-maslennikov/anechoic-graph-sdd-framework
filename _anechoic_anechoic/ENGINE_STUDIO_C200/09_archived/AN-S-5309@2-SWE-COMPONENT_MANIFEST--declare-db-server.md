---
atom_family: SPEC
atom_id: AN-S-5309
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

Declare DB Server

## Purpose

Create or open databases, execute SQL, and report server readiness.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C202"
  parent := "C200"
  name := "DB Server"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

```lean
import LocalDatabase

namespace Anechoic.DbServer

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase

def access : Api.Access where
  db.request_effects := [.create_database, .commit_transaction]

def health (binding : LocalBinding) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "Engine Runtime"]) "health" Unit StartupHealth

def create_database (binding : LocalBinding) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "create_database" DatabasePath CreatedDatabase
    (.database_request .create_database)

def open_database (binding : LocalBinding) (mode : AccessMode) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "open_database" DatabasePath (Connection mode)

def execute_query (binding : LocalBinding) (mode : AccessMode) : IpcContract access :=
  let (request, reply) := sql_signature mode
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "execute_query" request reply
    (match mode with | .ro => .none | .rw => .database_request .commit_transaction)

end Anechoic.DbServer
```
