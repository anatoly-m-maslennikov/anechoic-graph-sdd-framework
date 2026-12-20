---
atom_family: SPEC
atom_id: AN-S-5349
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

find_files

## Purpose

Enumerate the files admitted by the handle and selector.

## Formal Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def endpoint_identity : EndpointIdentity := ⟨.fileAdapter, "find_files", some .service⟩
def endpoint_id : String := "EP20"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.LocalFiles.read_access
```

## Formal Contract

```lean
def find_files : FormalSpec.Api.ImportContract access := Anechoic.LocalFiles.find_contract
```

## Formal Solution

```lean
@[endpoint]
def find_files (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadRequest) : FileReply FindResult :=
  if admits_read context ports request .fileFind then observe_find context ports request trace
  else .fail (.invalid_input "Expected an admitted directory or startup path")
```
