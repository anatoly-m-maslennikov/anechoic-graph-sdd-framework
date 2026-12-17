---
atom_family: SPEC
atom_id: AN-S-5330
container:
  component: C201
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

start_project

## Purpose

Accept startup for the admitted Project. Report readiness after Engine Runtime records the committed foreground projection.

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeStart
open Anechoic.Programmatic.RuntimeProjectAdmission (ProjectAdmission)

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "start_project", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeStart.contract binding
```

## Solution

```lean
@[solution_function]
def start_project (installed : InstalledFramework) (admission : ProjectAdmission)
    (registry : ServingRegistry) (state : RuntimeState) (trace : String) (request : Request) :
    RuntimeEndpoint.Reply StartedProject :=
  start_admitted_project installed admission registry state trace request
```
