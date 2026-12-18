---
atom_family: SPEC
atom_id: AN-S-5361
container:
  component: C215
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

publishToBeGraph

## Purpose

Compile Formal Spec declarations and their calls against the committed Model
and Structure. Publish the accepted subset with warnings for exclusions.

## Identity

```lean
import C215

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open FormalSpec.Api CanonBuilder FormalSpecBuilder

def entryIdentity : EntryIdentity := ⟨.architecture, "publishToBeGraph", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : IpcBinding) : IpcContract FormalSpecBuilder.access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "publishToBeGraph"
  output := BuildReply
  typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "Invalid Formal Spec build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit]
  caller := .only [.component "Engine Runtime"]
```

## Solution

```lean
@[solution_function]
def publishToBeGraph (invocation : Invocation FormalSpecBuilder.Basis) :
    BuildSolution invocation FormalSpecBuilder.Candidate where
  owner := .architecture
  work := .architecture invocation.basis.published_model invocation.basis.published_structure invocation.basis.declaration_snapshot
  publication :=
    read_inputs Anechoic.CanonAtomInputs.architecture fun inputs =>
      compile_inputs inputs fun checked_specs =>
        commit_publication_and_applied_hashes checked_specs FormalSpecBuilder.access
```
