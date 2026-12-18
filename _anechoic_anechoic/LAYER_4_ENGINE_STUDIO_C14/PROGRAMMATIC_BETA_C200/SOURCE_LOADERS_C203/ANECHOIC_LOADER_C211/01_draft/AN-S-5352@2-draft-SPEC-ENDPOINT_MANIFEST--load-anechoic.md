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

Stage carrier format data and record load attempts and parse failures.
C217 owns Model validation. C211 and Runtime synchronize protection
checks with staging release.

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
def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AnechoicLoad.contract binding
```

## Solution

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
