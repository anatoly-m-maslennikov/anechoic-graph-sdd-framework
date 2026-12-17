---
atom_family: SPEC
atom_id: AN-S-5351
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

apply_file_effects

## Purpose

Apply and confirm the admitted file mutations.

## Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def entryIdentity : EntryIdentity := ⟨.fileAdapter, "apply_file_effects", .endpoint⟩
```

## Contract

```lean
def entryContract := Anechoic.LocalFiles.apply_contract
```

## Solution

```lean
@[solution_function]
def apply_file_effects (context : FileContext) (ports : WritePorts) (trace : String)
    (request : ApplyRequest) : FileReply (List FileEditReceipt) :=
  if admits_plan context ports request then apply_ordered ports trace request.mutations
  else .fail (.invalid_input "Expected admitted, non-overlapping file mutations with matching payloads")
```
