---
atom_family: SPEC
atom_id: AN-S-5359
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

build_model

## Purpose

Build and publish the applicable Project Model and resolved Templates.

## Formal Identity

```lean
import EndpointAdmission
import ErrorPolicy
import CanonModelEndpoint

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.projectModel, "build_model", some .background⟩
def endpoint_id : String := "EP25"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := ModelCompiler.Contract.access
```

## Formal Contract

```lean
def build_model : FormalSpec.Api.IpcBinding → FormalSpec.Api.IpcContract access := ModelCompiler.Contract.build_model
```

## Formal Solution

```lean
@[endpoint]
def build_model := Anechoic.CanonModelEndpoint.build_model
```
