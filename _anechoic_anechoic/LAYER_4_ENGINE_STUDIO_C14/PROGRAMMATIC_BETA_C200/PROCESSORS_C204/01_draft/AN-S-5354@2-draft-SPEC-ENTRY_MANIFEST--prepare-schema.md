---
atom_family: SPEC
atom_id: AN-S-5354
container:
  component: C204
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

prepare_schema

## Identity

```lean
import C204

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.SchemaInstallation

def entryIdentity : EntryIdentity := ⟨.processors, "prepare_schema", .endpoint⟩
```

## Purpose

Install the AN-T-4513 Project database catalog from owning Components' Table DDL
Manifests. Return a commit receipt for exactly those tables and views.

## Contract declaration

Accept the installed catalog's version and basis for the opened Project
database. This operation has schema installation authority for the
bundled Table DDL. Row publication remains with each table owner.

```lean
def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.SchemaInstallation.contract binding
```

## Solution declaration

Check the installed bundle against the exact Beta table and view set.
Submit the bundled installation once through the database adapter.
Return the exact catalog and matching commit receipt after settlement.

```lean
@[solution_function]
def prepare_schema (database : ProjectDatabase) (installed : InstalledCatalog)
    (writer : WritePort InstalledCatalog) (trace : String) (request : PrepareRequest) :
    PipelineReply InstalledSchema :=
  if admits_installation database installed request then
    (validate_catalog installed trace).and_then fun catalog =>
      commit_catalog database writer request catalog trace
  else .failure (.invalid_input "Expected the installed schema basis for the opened Project database")
```
