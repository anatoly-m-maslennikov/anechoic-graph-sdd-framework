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

Install the fixed Stage 1 Project tables from the owners' Table DDL
Manifests. The receipt lists those tables. C217 owns the Model-based Atom
table and its Current formal hash view.

## Identity

```lean
import C204

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.SchemaInstallation

def entryIdentity : EntryIdentity := ⟨.processors, "prepare_schema", .endpoint⟩
```

## Contract

```lean
/-
Accept the installed catalog's version and basis for the opened Project
database. This operation has schema installation authority for the
bundled Table DDL. Row publication remains with each table owner.
-/

def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.SchemaInstallation.contract binding
```

## Solution

```lean
/-
Check the installed bundle against the ordered set of fixed Stage 1 tables.
Build one ordered transaction from the exact owner DDL. Verify the DuckDB
catalog definitions against the installed bundle inside that transaction.
An existing matching catalog can settle without replacing its objects.
An incompatible definition or an extra object in the owned schemas fails
the transaction. Submit through the opened Project's DB Adapter RW connection.
Return the exact catalog and matching commit receipt after settlement.
-/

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
