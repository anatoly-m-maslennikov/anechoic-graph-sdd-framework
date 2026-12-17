---
atom_family: SPEC
atom_id: AN-S-5347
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

open_file_read

## Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "open_file_read", .endpoint⟩
```

## Purpose

Give an admitted client read-only Project file access.

## Contract declaration

```lean
def entryContract := Anechoic.LocalFiles.open_read_contract
```

## Solution declaration

```lean
@[solution_function]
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
