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
  status: draft
  version: 4
  updated_at: '2026-12-24T11:30:30Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5354@3
---

## Summary

prepare_schema

## Purpose

Apply one component's fixed Table DDL and View DDL declarations on the
selected Project database. The shared Schema Setup library executes declared
definitions but never becomes their owner. C209 and C210 retain their identities.

A schema request identifies one owner, the exact installed catalog basis,
the issued owner-scoped writer and the selected Project database. Require the
complete roster for the selected image, with unique qualified object names
and matching owner, kind and CREATE target. Reject mixed owners, duplicate
names, a foreign writer or an altered catalog before dispatch.

For a regular Canon image that registers read views, install them after owner
tables and after the committed setup of any referenced upstream tables. Never
install a dependency under the view owner's grant. Verify the reflected
native definition by object kind inside the same transaction. Correlate the
receipt to the exact tables and views and retain unknown settlement without
retry. An explicitly selected table-only image remains table-only; missing
objects in a view-bearing image do not fall back to that roster.

C211 and C217 retain their fixed startup tables. C217 creates its `mrt_atoms`
table and current hash view in its publication transaction, not Schema Setup.
Regular Canon objects belong to C213, C214 or C215 individually.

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
open Anechoic.SchemaInstallation.Owned (CatalogMode PrepareOwned PreparedOwner TrustedCaller)

@[endpoint]
def prepare_schema (mode : CatalogMode) (database : ProjectDatabase) (trusted : TrustedCaller)
    (installed : InstalledCatalog) (commit : TransactionRequest → DatabaseReply CommitReceipt)
    (trace : String) (request : PrepareOwned) : PipelineReply PreparedOwner :=
  Anechoic.SchemaInstallation.Owned.prepareFor mode database trusted installed commit trace request
```
