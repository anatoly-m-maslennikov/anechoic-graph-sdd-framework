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

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C203"
  parent := "C200"
  name := "Source Loaders"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
structure StartLoadersRequest where
  project_folder : String
  anechoic_folder : String
  project_prefix : String

def StartLoadersRequest.valid (request : StartLoadersRequest) : Bool :=
  !request.project_folder.trimAscii.isEmpty && !request.project_prefix.trimAscii.isEmpty &&
    request.anechoic_folder != "." && request.anechoic_folder != ".." &&
    (request.anechoic_folder.startsWith "." || request.anechoic_folder.startsWith "_") &&
    !request.anechoic_folder.contains '/' && !request.anechoic_folder.contains '\\'

structure StopLoadersRequest where
  project_folder : String

def direct_endpoints : List (String × String) :=
  [("EP38", "start_loaders"), ("EP39", "stop_loaders")]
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
