---
atom_family: SPEC
atom_id: AN-S-5418
container:
  component: C202
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

health

## Purpose

Report readiness of the local Rust DB Server on its Unix socket before
any Project database has to be open.

### Acceptance

- Health does not admit, open, create, or query a Project database.
- Report a server fault through the existing typed health failure and, where an
  inventory check applies, report an inventory health issue separately; do not
  infer one from the other.
- The successful socket reply carries `ready` and `server_instance`, matching
  `StartupHealth`. Its instance is stable for the lifetime of the process
  and identifies the same server as a creation receipt.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "health", some .runtime_start_stop⟩
def endpoint_id : String := "EP4"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def health (binding : Anechoic.LocalDatabase.LocalBinding) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.health binding
```

## Formal Solution

```lean
@[endpoint]
def health (exchange : Exchange) (native : NativeOperations) (_ : Unit) : DatabaseReply StartupHealth :=
  reply (.ok (observe_readiness exchange native))
```
