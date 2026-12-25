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
  status: draft
  version: 3
  updated_at: '2026-12-23T20:41:27Z'
---

## Summary

build_model

## Purpose

Build and publish the applicable Project Model and resolved Templates.

Use the verified Canonical Model as the base. Select Project Config
contributions only from the settled C217 input publication for the selected
Project and exact retained C211 generation. Check Active revision, Project
ownership and the applicable Model Declaration Template. Keep exact carrier
identity, module identity and authored Formal Declaration; do not rediscover
files or use ordinary projected Atoms as executable Model inputs. Apply the
existing Model compiler's ownership, import and contribution admission rules,
including its distinct rejected-contribution and unavailable-compiler outcomes.

Produce the effective Model and its complete resolved Template catalog from
the checked compiler environment. Keep the compiled instance validator paired
to that output: a catalog-only update or a Canonical validator presented for an
extended Model is not a successful build. Bind the verified package to its Model
content before the owner write. In one C213 transaction, check the predecessor
basis and exact selected publication and replace Model, resolved Templates and
applied hashes together. Keep candidate compiler artifacts separate from the
serving artifacts until the matching C213 commit is confirmed. A confirmed
reply identifies its predecessor basis and the newly committed basis; refusal
and unknown settlement must not advance the Runtime or retry the write.

The C213 commit is not Project Ready. When the Model changes, C217 must first
reproject the same retained generation with the paired validator. Only then may
C214, C215 and the lifecycle tools rely on that effective basis.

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
