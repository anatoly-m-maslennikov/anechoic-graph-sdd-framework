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
  status: active
  version: 3
  updated_at: '2026-12-22T00:38:20Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5352@2
---

## Summary

load_anechoic

## Purpose

Stage parsed ANECHOIC Atoms and record format failures. Preserve authored
header keys and top-level section names and bodies without interpreting them
against a Project Model. Normalize line endings and outer section newlines
without removing Markdown indentation or trailing spaces.

An uncertain staging write produces no failed marker. If settlement of a
failure-marker write is itself unknown, retain the original error as primary,
report the overall outcome as unknown, and report only confirmed receipts. Do
not retry either write.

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
