---
atom_family: SPEC
atom_id: AN-S-5354
container:
  component: C204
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

prepare_schema

## Purpose

Install and verify the fixed Stage 1 tables. C217 owns the generated Atom
table and Current formal hash view.

## Identity

```lean
import C204

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.SchemaInstallation

def entryIdentity : EntryIdentity := ⟨.processors, "prepare_schema", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.SchemaInstallation.contract binding
```

## Solution

```lean
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)

@[solution_function]
def prepare_schema (database : ProjectDatabase) (installed : InstalledCatalog)
    (commit : TransactionRequest → DatabaseReply CommitReceipt) (trace : String) (request : PrepareRequest) :
    PipelineReply InstalledSchema :=
  if admits_installation database installed request then
    (validate_catalog installed trace).and_then fun catalog =>
      commit_catalog database commit request catalog trace
  else .failure (.invalid_input "Expected the installed schema basis for the opened Project database")
```
