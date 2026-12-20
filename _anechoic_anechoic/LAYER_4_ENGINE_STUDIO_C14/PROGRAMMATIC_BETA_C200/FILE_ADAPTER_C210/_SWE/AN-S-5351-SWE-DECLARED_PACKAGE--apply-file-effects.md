---
atom_family: SPEC
atom_id: AN-S-5351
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

apply_file_effects

## Purpose

Apply and confirm the admitted file mutations.

## Formal Identity

```lean
import C210

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalFiles

def endpoint_identity : EndpointIdentity := ⟨.fileAdapter, "apply_file_effects", some .service⟩
def endpoint_id : String := "EP22"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.LocalFiles.write_access
```

## Formal Contract

```lean
def apply_file_effects : FormalSpec.Api.ImportContract access := Anechoic.LocalFiles.apply_contract
```

## Formal Solution

```lean
@[endpoint]
def apply_file_effects (context : FileContext) (ports : WritePorts) (trace : String)
    (request : ApplyRequest) : FileReply (List FileEditReceipt) :=
  if admits_plan context ports request then apply_ordered ports trace request.mutations
  else .fail (.invalid_input "Expected admitted, non-overlapping file mutations with matching payloads")
```
