---
atom_family: SPEC
atom_id: AN-S-5354
container:
  component: C204
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 3
  updated_at: '2026-12-23T01:40:46Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5354@2
---

## Summary

prepare_schema

## Purpose

Apply one component's fixed Table DDL and View DDL declarations on the
selected Project database. The Beta Libraries grouping includes a shared
Schema Setup library alongside the DB and File Adapters. The library
executes declared definitions, but never becomes a table owner. This is a
Beta grouping: C209 and C210 keep their identities and Current imports.

A schema request identifies one owner component, the exact installed DDL
basis, the issued owner-scoped writer and the selected Project database.
Require exactly the owner's declared fixed catalog, with unique qualified
object names. Its component must match both its DDL declaration and its
row-writing authority. Reject mixed owners, duplicate names, a foreign
writer or an altered catalog before issuing DDL. Return a commit receipt for
that owner and exact table set; report uncertain settlement without retry.

C211 owns its fixed staging tables, C217 owns its fixed parsed/issue tables,
and C213 owns the fixed bootstrap Model and Template tables. The C217
`mrt_atoms` table and current hash view are not startup objects; C217
creates them in its publication transaction. Shared Canon record tables are
outside this live slice pending a single writer per table.

## Formal Identity

```lean
import C204

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.SchemaInstallation

def endpoint_identity : EndpointIdentity := ⟨.processors, "prepare_schema", some .runtime_start_stop⟩
def endpoint_id : String := "EP24"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.SchemaInstallation.Owned.access
```

## Formal Contract

```lean
def prepare_schema (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.SchemaInstallation.Owned.contract binding
```

## Formal Solution

```lean
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)
open Anechoic.SchemaInstallation.Owned (PrepareOwned PreparedOwner TrustedCaller)

@[endpoint]
def prepare_schema (database : ProjectDatabase) (trusted : TrustedCaller) (installed : InstalledCatalog)
    (commit : TransactionRequest → DatabaseReply CommitReceipt) (trace : String) (request : PrepareOwned) :
    PipelineReply PreparedOwner :=
  Anechoic.SchemaInstallation.Owned.prepare database trusted installed commit trace request
```
