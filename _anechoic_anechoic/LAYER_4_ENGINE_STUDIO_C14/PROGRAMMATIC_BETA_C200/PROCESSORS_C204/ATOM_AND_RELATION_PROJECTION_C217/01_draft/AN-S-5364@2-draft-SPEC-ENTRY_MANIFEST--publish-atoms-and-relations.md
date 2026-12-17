---
atom_family: SPEC
atom_id: AN-S-5364
container:
  component: C217
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

publish_atoms_and_relations

## Purpose

Validate staged Atoms against the applicable Model. Publish one row per
Atom revision in `atom_processor.mrt_atoms`, including its relations and
derived fields.

The published row uses Model ID and version with the derived carrier
Name and Path. Header and Content retain their source values. The
Relations column contains the resolved projection.

Published Atom Table DDL

## Identity

```lean
import C217

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection)

def entryIdentity : EntryIdentity := ⟨.atomProjection, "publish_atoms_and_relations", .endpoint⟩
```

## Contract

```lean
/-
Accept the matching C211 staging commit and the projection request
for its Project, Model and manifest. Return a publication receipt
only after the Atom, Relation and diagnostic rows commit on that database.
-/

def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AtomPublication.contract binding
```

## Solution

```lean
/-
Startup

Engine Runtime calls `publish_atoms_and_relations` with the committed staging
batch. The worker reads the batch and Model on the same Project database
and returns the publication commit. On bootstrap, Runtime uses that receipt
for Backend readiness.
-/

@[solution_function]
def publish_atoms_and_relations (database : ProjectDatabase) (reader : Connection .ro)
    (ports : ProjectionPorts) (trace : String) (input : ProjectionInput) :
    PipelineReply ProjectionCommit :=
  if admits_projection database reader input then
    (read_snapshot reader ports input.request trace).and_then fun snapshot =>
      (project_atoms ports snapshot trace).and_then fun rows =>
        commit_projection database ports input.request rows trace
  else .failure (.invalid_input "Expected the committed staging basis and matching Project database")
```
