---
atom_family: SPEC
atom_id: AN-S-5330
container:
  component: C201
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 3
  updated_at: '2026-12-24T15:41:13Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5330@2
---

## Summary

start_project

## Purpose

Accept startup for the admitted Project. Report readiness after Engine Runtime
records the committed foreground projection. For a release candidate that
requires Atom tools, do not expose the Project tool binding until C214 has
confirmed Structure on the same Model basis and C218 has verified the issued
binding. The binding must match the admitted Project root and control root,
Runtime and instance, selected DB and storage, confirmed C217 generation and
Model basis, and the C214 publication. C218 verifies its own issued read
handle and committed basis before making its port visible. C221 separately
verifies its own read-only opening, Project credential and captured data
basis; C218 and C221 may not share a credential or handle. No caller-supplied
path, grant, or basis may substitute for these owner-held inputs. Verification
must not write an Atom or stage source. A Project readiness reply alone is
not proof of tool availability.

C201 coordinates the startup sequence and binds the Project to the already
admitted Backend and MCP routes. C214 owns Structure writes; C218 has a
separately issued Project-scoped read handle and owns lifecycle file effects.
Do not make C201 the Structure, lifecycle, or query owner. Do not use another
owner's grant, broaden a transport component's Access, or fall back to Current.
Use only declared component imports and supported owner entrypoints. Review
and amend the owning Access declarations before implementing any missing edge.

If a required owner handoff refuses or has unknown settlement, expose no tool
binding for it and stop this release path without retry. Verify the production
launcher and real MCP operations in the pre-build local functional gate. Do
not count tool advertisement alone as successful lifecycle or query behavior.

The Active startup request/reply remains unchanged. Its subsequent release
binding gate is `ReleaseToolStartup.bindTools`: require the matching C217
foreground receipt, the C214 settlement on that Model and publication,
C218's verification of its own issued binding, and C221's independent scoped
RO opening. `ReleaseToolStartupChecks.lean` checks these comparisons. The
formal gate consumes owner observations; it does not grant the calls or
implement loading, building, or issuing credentials. Review the owning
Access declarations and exact entrypoints before implementation.

## Formal Identity

```lean
import C201

open FormalSpec Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (EndpointIdentity)
open Anechoic.Programmatic.RuntimeStart
open Anechoic.Programmatic.RuntimeProjectAdmission (ProjectAdmission)

def endpoint_identity : EndpointIdentity := ⟨.engineRuntime, "start_project", some .runtime_start_stop⟩
def endpoint_id : String := "EP11"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.Programmatic.RuntimeEndpoint.access
```

## Formal Contract

```lean
def start_project (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access :=
  Anechoic.Programmatic.RuntimeStart.contract binding
```

## Formal Solution

```lean
@[endpoint]
def start_project (installed : InstalledFramework) (admission : ProjectAdmission)
    (registry : ServingRegistry) (state : RuntimeState) (trace : String) (request : Request) :
    RuntimeEndpoint.Reply StartedProject :=
  start_admitted_project installed admission registry state trace request
```
