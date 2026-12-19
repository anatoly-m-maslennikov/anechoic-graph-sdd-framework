---
atom_family: SPEC
atom_id: AN-S-5336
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

reload_project_manifest

## Purpose

Accept committed Project Manifest settings for the serving Project.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EntryIdentity)
open Anechoic.Programmatic.RuntimeManifestReload

def entryIdentity : EntryIdentity := ⟨.engineRuntime, "reload_project_manifest", .endpoint⟩
```

## Formal Contract

```lean
def entryContract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract :=
  Anechoic.Programmatic.RuntimeManifestReload.contract binding
```

## Formal Solution

```lean
@[endpoint]
def reload_project_manifest (state : RuntimeState) (receipt : ManifestCommit) :
    RuntimeEndpoint.Reply AcceptedReload :=
  accept_committed_reload state receipt
```
