---
atom_family: SPEC
atom_id: AN-S-5348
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

open_file_write

## Purpose

Give an admitted Tool read/write Project file access.

## Formal Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def endpoint_identity : EndpointIdentity := ⟨.fileAdapter, "open_file_write", some .service⟩
def endpoint_id : String := "EP19"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.LocalFiles.read_access
```

## Formal Contract

```lean
def open_file_write : FormalSpec.Api.ImportContract access := Anechoic.LocalFiles.open_write_contract
```

## Formal Solution

```lean
@[endpoint]
def open_file_write (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ProjectOpen) : FileReply FileHandle :=
  open_project_handle context ports trace .rw request
```
