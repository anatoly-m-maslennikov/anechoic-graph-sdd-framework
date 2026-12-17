---
atom_family: SPEC
atom_id: AN-S-5348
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

open_file_write

## Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "open_file_write", .endpoint⟩
```

## Purpose

Give an admitted Tool read/write Project file access.

## Contract declaration

```lean
def entryContract := Anechoic.LocalFiles.open_write_contract
```

## Solution declaration

```lean
@[solution_function]
def open_file_write (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ProjectOpen) : FileReply FileHandle :=
  open_project_handle context ports trace .rw request
```
