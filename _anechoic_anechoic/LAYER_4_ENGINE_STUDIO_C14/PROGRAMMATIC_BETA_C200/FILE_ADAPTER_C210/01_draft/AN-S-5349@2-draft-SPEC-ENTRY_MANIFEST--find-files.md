---
atom_family: SPEC
atom_id: AN-S-5349
container:
  component: C210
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

find_files

## Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "find_files", .endpoint⟩
```

## Purpose

Enumerate the files admitted by the handle and selector.

## Contract declaration

```lean
def entryContract := Anechoic.LocalFiles.find_contract
```

## Solution declaration

```lean
@[solution_function]
def find_files (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadRequest) : FileReply FindResult :=
  if admits_read context ports request .fileFind then observe_find context ports request trace
  else .fail (.invalid_input "Expected an admitted directory or startup path")
```
