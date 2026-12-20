---
atom_family: SPEC
atom_id: AN-S-5350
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

read_file

## Purpose

Read the exact admitted Project file.

## Formal Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def endpoint_identity : EndpointIdentity := ⟨.fileAdapter, "read_file", some .service⟩
def endpoint_id : String := "EP21"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.LocalFiles.read_access
```

## Formal Contract

```lean
def read_file : FormalSpec.Api.ImportContract access := Anechoic.LocalFiles.read_contract
```

## Formal Solution

```lean
@[endpoint]
def read_file (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadRequest) : FileReply FileReadResult :=
  if admits_read context ports request .fileRead then observe_read ports request.path trace
  else .fail (.invalid_input "Expected an admitted file path")
```
