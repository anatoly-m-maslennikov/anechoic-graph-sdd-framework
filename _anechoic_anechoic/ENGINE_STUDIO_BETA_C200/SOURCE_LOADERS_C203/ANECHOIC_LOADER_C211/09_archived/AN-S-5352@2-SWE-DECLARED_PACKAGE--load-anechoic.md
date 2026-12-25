---
atom_family: SPEC
atom_id: AN-S-5352
container:
  component: C211
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

load_anechoic

## Purpose

Stage parsed ANECHOIC carriers and record format failures.

## Formal Identity

```lean
import C211

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic (WatcherAdmission)
open Anechoic.Foreground Anechoic.AnechoicLoad

def endpoint_identity : EndpointIdentity := ⟨.anechoicLoader, "load_anechoic", some .background⟩
def endpoint_id : String := "EP23"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.AnechoicLoad.access
```

## Formal Contract

```lean
def load_anechoic (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.AnechoicLoad.contract binding
```

## Formal Solution

```lean
@[endpoint]
def load_anechoic (database : ProjectDatabase) (watcher : WatcherAdmission) (ports : LoadPorts)
    (trace : String) (request : LoadRequest) : PipelineReply StagingCommit :=
  if admits_load database watcher request then
    (record_started ports database request trace).and_then fun _ =>
      let staged := (capture_carriers ports request trace).and_then (commit_staging ports database request trace)
      record_confirmed_failure ports database request trace staged
  else .failure (.invalid_input "Expected an ordered ANECHOIC batch for the Project watcher")
```
