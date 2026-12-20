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
  status: draft
  version: 3
  updated_at: '2026-12-19T16:35:43Z'
---

## Summary

Declare Source Loaders

## Purpose

Keep staging current with changes to the Project's source files.

## Formal Identity

```lean
import BetaComponentIdentity
import RuntimeEndpoint

open Anechoic.Programmatic FormalSpec FormalSpec.Api
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeEndpoint (StartLoadersRequest StopLoadersRequest)

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C203"
  parent := "C200"
  name := "Source Loaders"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
def direct_endpoints : List (String × EndpointIdentity) :=
  [("EP38", ⟨.sourceLoaders, "start_loaders", some .runtime_start_stop⟩),
   ("EP39", ⟨.sourceLoaders, "stop_loaders", some .runtime_start_stop⟩)]
```

## Formal Access

```lean
def access : Api.Access := {}
```

## Formal Contract

```lean
def start_loaders (binding : IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "start_loaders" StartLoadersRequest
  output := RuntimeEndpoint.Reply Unit
  typed_errors := RuntimeEndpoint.typed_errors Unit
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


-- C211 owns this operation. It attaches as C211 and starts the foreground load.
abbrev StartAnechoicLoader :=
  RuntimeEndpoint.StartLoadersRequest → RuntimeWatcher.Request → RuntimeEndpoint.Reply RuntimeWatcher.Subscription

-- C211 acknowledges only after its work and subscription have settled.
abbrev StopAnechoicLoader := RuntimeScope → RuntimeEndpoint.Reply Unit

private def owns_loader_scope (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState) : Bool :=
  let scope := admission.project.boot.scope
  ownsServingProject admission.registry scope && state.config.map BootInput.scope == some scope

@[endpoint]
def start_loaders (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState) (trace : String)
    (start_anechoic_loader : StartAnechoicLoader) (request : RuntimeEndpoint.StartLoadersRequest) : RuntimeEndpoint.Reply Unit := do
  if !owns_loader_scope admission state || !request.valid || request != admission.project.loader_request then
    throw (.invalid_input "Loader request does not match the admitted Project")
  let scope := admission.project.boot.scope
  let unavailable := FormalSpec.CallError.internal_error RuntimeEndpoint.Fault.watcher_unavailable trace
  let some watcher := state.watcher | throw unavailable
  if state.stage != .anechoicRunning || watcher.scope != scope || watcher.id.trimAscii.isEmpty then
    throw unavailable
  let roots := watcher.roots .anechoic
  let subscription ← start_anechoic_loader request ⟨scope, roots⟩
  if subscription != ⟨scope, watcher.id, roots⟩ then
    throw (.internal_error (.loader_start_outcome_unknown scope) trace)
  pure ()

@[endpoint]
def stop_loaders (admission : RuntimeProjectAdmission.ProjectAdmission) (state : RuntimeState)
    (stop_anechoic_loader : StopAnechoicLoader) (request : RuntimeEndpoint.StopLoadersRequest) : RuntimeEndpoint.Reply Unit := do
  if !owns_loader_scope admission state || request.project_folder != admission.project.root then
    throw (.invalid_input "Loader stop does not match the admitted Project")
  stop_anechoic_loader admission.project.boot.scope
```
