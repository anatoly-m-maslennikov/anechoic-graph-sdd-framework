---
atom_family: SPEC
atom_id: AN-S-5346
container:
  component: C209
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

provision_database

## Purpose

Forward authorized database creation to the DB Server.

## Identity

```lean
import C209

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbAdapter.Solution

def entryIdentity : EntryIdentity := ⟨.dbAdapter, "provision_database", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) :=
  Anechoic.DbAdapter.provision_database binding
```

## Solution

```lean
/-
The Endpoint Solutions below dispatch once to C202. Use the server
instance and invocation ID to correlate the response. Check both
success and error payloads against the admitted operation, including
path and transaction IDs where the payload reports them. A confirmed
creation in an error reply must name the requested path and server.
Forward validated typed errors with their traces and warnings.

For create and write, keep the outcome unknown when dispatch was
possible and the transport supplies no valid terminal reply. Return a
server-unavailable error when the transport proves it did not dispatch.
-/

@[solution_function]
def provision_database (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  provision_on_server exchange server database
```
