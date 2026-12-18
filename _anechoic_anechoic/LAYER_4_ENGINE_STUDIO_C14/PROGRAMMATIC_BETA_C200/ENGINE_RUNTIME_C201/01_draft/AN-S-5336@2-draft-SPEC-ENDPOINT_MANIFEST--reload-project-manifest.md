---
atom_family: SPEC
atom_id: AN-S-5336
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

reload_project_manifest

## Purpose

Accept committed Project Manifest settings for the serving Project.

## Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeManifestReload

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "reload_project_manifest", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeManifestReload.contract binding
```

## Solution

```lean
@[solution_function]
def reload_project_manifest (state : RuntimeState) (receipt : ManifestCommit) :
    RuntimeEndpoint.Reply AcceptedReload :=
  accept_committed_reload state receipt
```
