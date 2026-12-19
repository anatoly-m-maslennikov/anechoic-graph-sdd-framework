---
atom_family: SPEC
atom_id: AN-S-5359
container:
  component: C213
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-16T16:49:59Z'
---

## Summary

build_model

## Purpose

Build and publish the applicable Project Model and resolved Templates.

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
@[endpoint]
def build_model := Anechoic.CanonModelEndpoint.build_model
```
