---
atom_family: SPEC
atom_id: AN-S-5416
container:
  component: C213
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

bootstrap_model

## Purpose

Commit the shipped Model and its Templates to the opened Project database.

## Formal Identity

```lean
import C204

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.BootstrapModel
open Anechoic.SchemaInstallation (InstalledSchema)

def endpoint_identity : EndpointIdentity := ⟨.projectModel, "bootstrap_model", some .runtime_start_stop⟩
def endpoint_id : String := "EP37"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.BootstrapModel.access
```

## Formal Contract

```lean
def bootstrap_model (binding : Api.IpcBinding) : Api.IpcContract access :=
  Anechoic.BootstrapModel.contract binding
```

## Formal Solution

```lean
@[endpoint]
def bootstrap_model (database : ProjectDatabase) (installed : InstalledFramework) (schema : InstalledSchema)
    (bundle : InstalledModel) (writer : WritePort InstalledModel) (trace : String)
    (request : BootstrapRequest) : PipelineReply BootstrapCommit :=
  if !admits_request database installed request then .failure (.invalid_input "Invalid bootstrap request")
  else if !admits_publication database installed schema bundle then .failure (.internal_error .wrong_snapshot trace)
  else publish_installed_model database schema bundle writer request trace
```
