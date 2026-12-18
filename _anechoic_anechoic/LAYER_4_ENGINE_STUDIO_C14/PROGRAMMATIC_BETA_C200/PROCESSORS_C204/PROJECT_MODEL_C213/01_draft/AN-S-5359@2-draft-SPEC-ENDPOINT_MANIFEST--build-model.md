---
atom_family: SPEC
atom_id: AN-S-5359
container:
  component: C213
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-16T16:49:59Z'
---

## Summary

build_model

## Purpose

Build from Canonical and add admitted Project Manifests in order. Publish
Canonical with warnings when all additions are skipped. A Project compiler
failure reports an error and selects validated Canonical for serving,
without a Model publication. A Canonical validation failure keeps the
startup selection.

## Identity

```lean
import EndpointAdmission
import ErrorPolicy
import CanonModelEndpoint

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.projectModel, "build_model", .endpoint⟩
```

## Contract

```lean
def entryContract := ModelCompiler.Contract.build_model
```

## Solution

```lean
def entrySolution := Anechoic.CanonModelEndpoint.build_model
```
