---
atom_family: SPEC
atom_id: AN-S-5352
container:
  component: C211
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

load_anechoic

## Identity

```lean
import C211

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic (WatcherAdmission)
open Anechoic.Foreground Anechoic.AnechoicLoad

def entryIdentity : EntryIdentity := ⟨.anechoicLoader, "load_anechoic", .endpoint⟩
```

## Purpose

Parse the carrier format into `anechoic_loader.stg_atoms`. Record format
failures in `stg_ops_ingestion_issues_atoms` and started and terminal attempts
in `stg_ops_load_attempts`. Model validation belongs to the Atom Processor.

Use the [ingestion issue Table DDL](AN-S-5865@1-draft-SPEC-TABLE_DDL--define-anechoic-ingestion-issues.md)
for carrier format failures.

## Contract declaration

Accept one ordered watcher batch and attempt ID from Engine Runtime for
the same Project. A completed staging transaction returns its committed
batch and database receipt. The batch contains only paths and carrier
format data. Model validation belongs to C217.

```lean
def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AnechoicLoad.contract binding
```

## Solution declaration

Record Started before capture. For each changed or moved carrier, stage
its parsed row or record its format issue. Replace stale rows at
affected paths and remove the old path on a move. Commit the staging
changes, issues and Done status together.

After a confirmed failure, record Failed once. When the staging
transaction's outcome is unknown, keep Started and return the error.

```lean
@[solution_function]
def load_anechoic (database : ProjectDatabase) (watcher : WatcherAdmission) (ports : LoadPorts)
    (trace : String) (request : LoadRequest) : PipelineReply StagingCommit :=
  if admits_load database watcher request then
    (record_started ports database request trace).and_then fun _ =>
      let staged := (capture_carriers ports request trace).and_then (commit_staging ports database request trace)
      record_confirmed_failure ports database request trace staged
  else .failure (.invalid_input "Expected an ordered ANECHOIC batch for the Project watcher")
```
