---
atom_family: SPEC
atom_id: AN-S-5352
container:
  component: C211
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

load_anechoic

## Purpose

Parse the carrier format into `anechoic_loader.stg_atoms`. Record format
failures in `stg_ops_ingestion_issues_atoms` and started and terminal attempts
in `stg_ops_load_attempts`. Model validation belongs to the Atom Processor.

Use the ingestion issue Table DDL
for carrier format failures.

## Identity

```lean
import C211

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic (WatcherAdmission)
open Anechoic.Foreground Anechoic.AnechoicLoad

def entryIdentity : EntryIdentity := ⟨.anechoicLoader, "load_anechoic", .endpoint⟩
```

## Contract

```lean
/-
Accept one ordered watcher batch and attempt ID from Engine Runtime for
the same Project. A completed staging transaction returns its committed
batch and database receipt. The batch contains only paths and carrier
format data. Model validation belongs to C217.
-/

def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AnechoicLoad.contract binding
```

## Solution

```lean
/-
Startup

Engine Runtime enables the watcher subscription after bootstrap Model publication.
`load_anechoic` stages one initial or changed batch. A successful reply
identifies that batch and carries the matching database commit. The
Endpoint Solution owns the Started, Done and Failed attempt writes.

Record Started before capture. For each changed or moved carrier, stage
its parsed row version or record its format issue. Close changed
intervals at the new generation. A move closes its old path. An
unchanged row retains its interval. Commit the version changes,
ingestion issues, Done status and retained generation binding together.

C201 keeps a generation while queued, in-flight or unknown work still
needs it. After C201 confirms release, C211 can retire that generation
and remove closed intervals unreachable from every retained generation.
Keep the latest generation and the durable attempt-to-generation binding.

After a confirmed failure, record Failed once. When the staging
transaction's outcome is unknown, keep Started and return the error.
-/

@[solution_function]
def load_anechoic (database : ProjectDatabase) (watcher : WatcherAdmission) (ports : LoadPorts)
    (trace : String) (request : LoadRequest) : PipelineReply StagingCommit :=
  if admits_load database watcher request then
    (record_started ports database request trace).and_then fun _ =>
      let staged := (capture_carriers ports request trace).and_then (commit_staging ports database request trace)
      record_confirmed_failure ports database request trace staged
  else .failure (.invalid_input "Expected an ordered ANECHOIC batch for the Project watcher")
```
