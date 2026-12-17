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

Publish Boundaries, Contracts, and Solutions in `canon.mrt_formal_spec`.
Derive the To-Be graph from this table when conformance is introduced.
Report warnings for the skipped Endpoint Specs and their dependents.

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
/-
Startup

The Runtime Architecture trigger starts `publishToBeGraph`. A one-shot worker
uses the committed Model and Structure and returns the graph publication outcome.

Read the committed Model and Structure with the active Formal Spec
declarations. Check each declaration and its calls. Report rejected
Specs and their dependents as warnings. Publish the checked set, which
can be empty.

Use the Canon attempt admission before execution. After the pending row
commits, commit the Formal Spec and Last handled hashes together. Settle
the original attempt row and record its diagnostics before replying. If a step fails, end that
build path and preserve its errors, warnings, and known effects.
-/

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
