---
atom_family: SPEC
atom_id: AN-S-5416
container:
  component: C213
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

bootstrap_model

## Identity

```lean
import C204

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.BootstrapModel
open Anechoic.SchemaInstallation (InstalledSchema)

def entryIdentity : EntryIdentity := ⟨.projectModel, "bootstrap_model", .seed⟩
```

## Purpose

Commit the shipped Model and its Templates to the opened Project database.

## Contract declaration

```lean
def installed_seed : InstalledFramework → SeedContract := seedContract bootstrapModelSeed

def entryContract (binding : Api.IpcBinding) : Api.IpcContract Anechoic.BootstrapModel.access :=
  Anechoic.BootstrapModel.contract binding
```

## Solution declaration

```lean
@[solution_function]
def bootstrap_model (database : ProjectDatabase) (installed : InstalledFramework) (schema : InstalledSchema)
    (bundle : InstalledModel) (writer : WritePort InstalledModel) (trace : String)
    (request : BootstrapRequest) : PipelineReply BootstrapCommit :=
  if !admits_request database installed request then .failure (.invalid_input "Invalid bootstrap request")
  else if !admits_publication database installed schema bundle then .failure (.internal_error .wrong_snapshot trace)
  else publish_installed_model database schema bundle writer request trace
```
