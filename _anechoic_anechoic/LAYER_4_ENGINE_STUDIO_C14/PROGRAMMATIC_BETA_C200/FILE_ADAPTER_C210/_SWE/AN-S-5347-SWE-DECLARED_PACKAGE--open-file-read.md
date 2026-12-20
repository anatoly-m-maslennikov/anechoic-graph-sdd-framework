---
atom_family: SPEC
atom_id: AN-S-5347
container:
  component: C210
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

open_file_read

## Purpose

Give an admitted client read-only Project file access.

## Formal Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def endpoint_identity : EndpointIdentity := ⟨.fileAdapter, "open_file_read", some .service⟩
def endpoint_id : String := "EP18"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.LocalFiles.read_access
```

## Formal Contract

```lean
def open_file_read : FormalSpec.Api.ImportContract access := Anechoic.LocalFiles.open_read_contract
```

## Formal Solution

```lean
@[endpoint]
def open_file_read (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadOpen) : FileReply ReadSession :=
  match request with
  | .startup target =>
    if admits_startup_path context target then .ok (.startup target)
    else .fail (.invalid_input "Expected a configured startup path")
  | .project root =>
    let opened := open_project_handle context ports trace .ro root
    ⟨opened.result.map ReadSession.project, opened.warnings, opened.confirmed_effects⟩
```
