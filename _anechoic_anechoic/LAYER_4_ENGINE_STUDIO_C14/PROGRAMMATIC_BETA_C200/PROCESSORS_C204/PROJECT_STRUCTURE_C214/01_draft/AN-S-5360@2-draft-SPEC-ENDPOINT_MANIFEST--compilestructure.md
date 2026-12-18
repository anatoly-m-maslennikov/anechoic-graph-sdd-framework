---
atom_family: SPEC
atom_id: AN-S-5360
container:
  component: C214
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

compileStructure

## Purpose

Publish `canon.mrt_project`, `canon.mrt_components`, and
`canon.mrt_endpoints`. Canon records the build attempt and diagnostics.
The reply includes warnings for skipped identities and their dependents.

## Identity

```lean
import C214

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open FormalSpec.Api CanonBuilder StructureBuilder

def entryIdentity : EntryIdentity := ⟨.projectStructure, "compileStructure", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : IpcBinding) : IpcContract StructureBuilder.access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "compileStructure"
  output := BuildReply
  typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "Invalid Structure build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit]
  caller := .only [.component "Engine Runtime"]
```

## Solution

```lean
/-
Startup

The Runtime Structure trigger starts `compileStructure`. A one-shot worker
reads the committed Model and Component identities, then returns the build outcome.

Read the committed Model, resolved Templates, and active identities.
Compile valid Project, Component, and Endpoint identities. Report skipped
identities and their dependents as warnings. With no usable Project,
publish empty identity sets and the warnings.

Use the Canon attempt admission before execution. After the pending row
commits, commit the accepted identities and Last handled hashes together.
Write the Structure output basis, published Model basis, and Component
Identity input basis on the same canon.mrt_project row.
Settle the original attempt row and record its diagnostics before replying. If a step fails, end that
build path and preserve its errors, warnings, and known effects.
-/

@[solution_function]
def compileStructure (invocation : Invocation StructureBuilder.Basis) :
    BuildSolution invocation StructureBuilder.Candidate where
  owner := .projectStructure
  work := .structure invocation.basis.published_model invocation.basis.identity_snapshot
  publication :=
    read_inputs Anechoic.CanonAtomInputs.structure_input fun inputs =>
      compile_inputs inputs fun identities =>
        commit_publication_and_applied_hashes identities StructureBuilder.access
```
