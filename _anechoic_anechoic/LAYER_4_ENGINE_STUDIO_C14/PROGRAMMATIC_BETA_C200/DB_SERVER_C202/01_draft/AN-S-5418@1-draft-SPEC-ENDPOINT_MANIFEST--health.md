---
atom_family: SPEC
atom_id: AN-S-5418
container:
  component: C202
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---

## Summary

health

## Purpose

Report DB Server readiness to Engine Runtime.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "health", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbServer.health binding
```

## Solution

```lean
/-
The Rust DB Server runs as a local process and serves a Unix socket. Engine Runtime launches it and probes readiness through the private `health` Endpoint. The server can report readiness before opening a database. The DB Adapter calls database Endpoints after readiness. The server accepts more than one database path.
-/

@[solution_function]
def health (exchange : Exchange) (native : NativeOperations) (_ : Unit) : DatabaseReply StartupHealth :=
  reply (.ok (observe_readiness exchange native))
```
