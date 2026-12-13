---
atom_family: SPEC
atom_id: AN-S-5320
container:
  component: C204
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

Declare Project Model

## Purpose

Compile and validate the staged Project Model Manifests against the
prebuilt Canonical Model. Resolve Project Templates and publish a
validated result with the matching Last handled hashes.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C213',
    layer=3,
    name='Project Model',
    viewpoint_whitelist=['SPEC'],
)
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def component_boundaries := (manifest .projectModel).allow
```

## Component Contract

```lean
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def component_api := componentInventory .projectModel
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def component_solution := (manifest .projectModel).solution
```

### Startup

The Runtime Model trigger starts `compileModelAndTemplates`. A one-shot worker
reads the current Model Manifests and Templates from staged tables
through the DB Adapter in RO mode. Its RW scope covers the compiled
Model, resolved Templates, and Last handled formal hashes.

The [Model Engine Solution](../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
defines the typed read, compile, and publish path. The Endpoint replies
only after an explicit terminal outcome. It uses the
[Behavior Policies](../../_SPEC/FORMAL_LEAN/policy-library/PilotGuarantees.lean)
for error delivery, status, call and effect authority, real success,
and failure settlement. It makes no idempotency claim.

The inherited C200 Method Standards apply to C213 and its source.
They remain outside the Boundaries, Contract, and Solution declarations.
The [rule inventory](../../_SPEC/FORMAL_LEAN/README.md#programmatic-beta-rules)
lists the Drafts and their evidence.

## Exact Spec references

- [AN-S-5359@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5359@2-draft-SPEC-ENTRY_MANIFEST--compilemodelandtemplates.md) · compileModelAndTemplates
- [AN-S-5416@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5416@2-draft-SPEC-ENTRY_MANIFEST--bootstrap-model.md) · bootstrap_model
