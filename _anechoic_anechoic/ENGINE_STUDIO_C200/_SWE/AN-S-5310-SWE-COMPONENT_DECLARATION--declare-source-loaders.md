---
atom_family: SPEC
atom_id: AN-S-5310
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 5
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5310@4
---

## Summary

Declare Source Loaders

## Purpose

Keep staging current with changes to the Project's source files.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C203"
  parent := "C200"
  name := "Source Loaders"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
  order_number := some 3
  execution := some "In-Process"
def direct_endpoints : List (String × EndpointIdentity) :=
  [("EP38", ⟨.sourceLoaders, "start_loaders", some .runtime_start_stop⟩),
   ("EP39", ⟨.sourceLoaders, "stop_loaders", some .runtime_start_stop⟩)]
```

## Formal Access

```lean
open FormalSpec FormalSpec.Api
open Anechoic.Programmatic.RuntimeEndpoint (StartLoadersRequest StopLoadersRequest)
open Anechoic.AnechoicLoad (LoadRequest StagingCommit)
open Anechoic.Foreground (PipelineReply)

def access : Api.Access where
  calls := [⟨"C211", "load_anechoic"⟩]
```

## Formal Contract

```lean
def start_loaders (binding : IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "start_loaders" StartLoadersRequest
  output := RuntimeEndpoint.Reply StagingCommit
  typed_errors := RuntimeEndpoint.typed_errors StagingCommit
  calls := [⟨⟨"C211", "load_anechoic"⟩, LoadRequest, PipelineReply StagingCommit, none⟩]
  delegated_effects := Anechoic.AnechoicLoad.access.db.rw.map Api.DeclaredEffect.write_db
  side_effects := .none
  owner_effect := .start_source_loaders

def stop_loaders (binding : IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "stop_loaders" StopLoadersRequest
  output := RuntimeEndpoint.Reply Unit
  typed_errors := RuntimeEndpoint.typed_errors Unit
  side_effects := .none
  owner_effect := .stop_source_loaders
```

## Formal Solution

```lean
import C201
import C211

open Anechoic.AnechoicLoad (LoadRequest StagingCommit)
open Anechoic.Foreground (PipelineReply)

-- The C211 owner uses the shared watcher for this foreground request.
abbrev StartAnechoicLoader := LoadRequest → PipelineReply StagingCommit

-- C211 acknowledges only after its work and subscription have settled.
abbrev StopAnechoicLoader := RuntimeScope → RuntimeEndpoint.Reply Unit

private def owns_loader_scope (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState) : Bool :=
  let scope := admission.project.boot.scope
  ownsServingProject admission.registry scope && state.config.map BootInput.scope == some scope

@[endpoint]
def start_loaders (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState) (trace : String)
    (foreground : LoadRequest) (start_anechoic_loader : StartAnechoicLoader)
    (request : RuntimeEndpoint.StartLoadersRequest) : RuntimeEndpoint.Reply StagingCommit := do
  if !owns_loader_scope admission state || !request.valid || request != admission.project.loader_request then
    throw (.invalid_input "Loader request does not match the admitted Project")
  let scope := admission.project.boot.scope
  let unavailable := FormalSpec.CallError.internal_error RuntimeEndpoint.Fault.watcher_unavailable trace
  let some watcher := state.watcher | throw unavailable
  if state.stage != .anechoicRunning || watcher.scope != scope || watcher.id.trimAscii.isEmpty then
    throw unavailable
  let roots := watcher.roots .anechoic
  let batch := foreground.batch
  if batch.scope != scope || batch.watcher != watcher.id || batch.phase != .foreground ||
      batch.coveredPaths != roots then
    throw (.invalid_input "Foreground batch does not match the admitted watcher")
  let loaded := start_anechoic_loader foreground
  match loaded.result with
  | .error errors =>
    if loaded.is_unknown then throw (.internal_error (.loader_start_outcome_unknown scope) trace)
    else
      match Anechoic.Foreground.required_step_error trace errors.first with
      | .invalid_input issue => throw (.invalid_input issue)
      | .internal_error failure cause_trace =>
        throw (.internal_error (.loader_start_failed failure) cause_trace)
  | .ok committed =>
    let receipt := committed.batch_commit.receipt
    if receipt.loader != .anechoic || !Anechoic.Programmatic.Endpoint.matchesLoaderBatch batch receipt ||
        committed.attempt_id != foreground.attempt_id then
      throw (.internal_error (.loader_start_outcome_unknown scope) trace)
    pure committed

@[endpoint]
def stop_loaders (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState)
    (stop_anechoic_loader : StopAnechoicLoader) (request : RuntimeEndpoint.StopLoadersRequest) : RuntimeEndpoint.Reply Unit := do
  if !owns_loader_scope admission state || request.project_folder != admission.project.root then
    throw (.invalid_input "Loader stop does not match the admitted Project")
  stop_anechoic_loader admission.project.boot.scope
```
