---
atom_family: SPEC
atom_id: AN-S-5329
container:
  component: C201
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

admit_project

## Purpose

Bind an enabled Project to its admitted Runtime using the settings and Manifest already read by Engine Runtime.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeProjectAdmission

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "admit_project", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeProjectAdmission.contract binding
```

## Formal Solution

```lean
@[endpoint]
def admit_project (inputs : StartupInputs) (registry : ServingRegistry) (trace : String)
    (request : Request) : RuntimeEndpoint.Reply ProjectAdmission :=
  admit_enabled_project inputs registry trace request
```
