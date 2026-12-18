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

Compile Project, Component, and Endpoint identities against the committed
Model. Publish valid identities and warn on skipped identities and their
dependents. Publish empty identity sets when no Project is usable.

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
