---
atom_family: SPEC
atom_id: AN-S-5361
container:
  component: C215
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

publishToBeGraph

## Purpose

Build the publishable Formal Spec from the admitted declarations.

## Formal Identity

```lean
import C215

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open FormalSpec.Api CanonBuilder FormalSpecBuilder

def endpoint_identity : EndpointIdentity := ⟨.architecture, "publishToBeGraph", some .background⟩
def endpoint_id : String := "EP27"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := FormalSpecBuilder.access
```

## Formal Contract

```lean
def publishToBeGraph (binding : IpcBinding) : IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "publishToBeGraph"
  output := BuildReply
  typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "Invalid Formal Spec build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit]
  caller := .only [.component "Engine Runtime"]
```

## Formal Solution

```lean
@[endpoint]
def publishToBeGraph (invocation : Invocation FormalSpecBuilder.Basis) :
    BuildSolution invocation FormalSpecBuilder.Candidate where
  owner := .architecture
  work := .architecture invocation.basis.published_model invocation.basis.published_structure invocation.basis.declaration_snapshot
  candidate_warnings := FormalSpecBuilder.Candidate.warnings
  publication :=
    read_inputs Anechoic.CanonAtomInputs.architecture fun inputs =>
      compile_inputs inputs fun checked_specs =>
        commit_publication_and_applied_hashes checked_specs FormalSpecBuilder.access
```
