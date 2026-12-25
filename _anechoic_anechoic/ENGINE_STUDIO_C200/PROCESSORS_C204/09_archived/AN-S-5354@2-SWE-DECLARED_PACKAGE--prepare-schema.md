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
  status: archived
  version: 2
  updated_at: '2026-12-23T01:40:46Z'
---

## Summary

prepare_schema

## Purpose

Install and verify the fixed Stage 1 tables. C217 owns the generated Atom
table and Current formal hash view.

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
def access : FormalSpec.Api.Access := Anechoic.SchemaInstallation.access
```

## Formal Contract

```lean
def prepare_schema (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.SchemaInstallation.contract binding
```

## Formal Solution

```lean
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)

@[endpoint]
def prepare_schema (database : ProjectDatabase) (installed : InstalledCatalog)
    (commit : TransactionRequest → DatabaseReply CommitReceipt) (trace : String) (request : PrepareRequest) :
    PipelineReply InstalledSchema :=
  if admits_installation database installed request then
    (validate_catalog installed trace).and_then fun catalog =>
      commit_catalog database commit request catalog trace
  else .failure (.invalid_input "Expected the installed schema basis for the opened Project database")
```
