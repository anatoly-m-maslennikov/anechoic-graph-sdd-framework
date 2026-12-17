---
atom_family: SPEC
atom_id: AN-S-5329
container:
  component: C201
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

admit_project

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeProjectAdmission

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "admit_project", .endpoint⟩
```

## Purpose

Bind an enabled Project to its admitted Runtime using the settings and Manifest already read by Engine Runtime.

## Contract declaration

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeProjectAdmission.contract binding
```

## Solution declaration

```lean
@[solution_function]
def admit_project (inputs : StartupInputs) (registry : ServingRegistry) (trace : String)
    (request : Request) : RuntimeEndpoint.Reply ProjectAdmission :=
  admit_enabled_project inputs registry trace request
```
