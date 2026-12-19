---
atom_family: SPEC
atom_id: AN-S-5350
container:
  component: C210
tier: 2
context:
  template: declared_package_manifest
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

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "read_file", .endpoint⟩
```

## Formal Contract

```lean
def entryContract := Anechoic.LocalFiles.read_contract
```

## Formal Solution

```lean
@[endpoint]
def read_file (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadRequest) : FileReply FileReadResult :=
  if admits_read context ports request .fileRead then observe_read ports request.path trace
  else .fail (.invalid_input "Expected an admitted file path")
```
