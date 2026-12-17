---
atom_family: SPEC
atom_id: AN-S-5350
container:
  component: C210
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

read_file

## Purpose

Read the exact admitted Project file.

## Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "read_file", .endpoint⟩
```

## Contract

```lean
def entryContract := Anechoic.LocalFiles.read_contract
```

## Solution

```lean
/-
Engine Runtime can read and find the exact startup files supplied by its
configured inputs before Project admission. For Project files, resolve
the issued handle and canonical path against the caller's scoped grant.

Apply each admitted write after checking the expected file state and
payload. Confirm the effects from readback. Stop at the first failure
and return the verified effects from the completed mutations.
-/

@[solution_function]
def read_file (context : FileContext) (ports : ReadPorts) (trace : String)
    (request : ReadRequest) : FileReply FileReadResult :=
  if admits_read context ports request .fileRead then observe_read ports request.path trace
  else .fail (.invalid_input "Expected an admitted file path")
```
