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
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def component_api := admittedComponentInventory .projectModel
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def component_solution := (manifest .projectModel).solution
```

### Startup

Engine Runtime or another Component calls `rebuild_model`. The worker reads
active Model Manifests and Templates from `atom_processor.mrt_atoms`.
Canon publishes `mrt_model`, `mrt_resolved_templates`, and Model's
`ops_canon_applied` rows together. Canon records the attempt and diagnostic
rows in a separate transaction before the reply.

The [Model Engine Solution](../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
defines the typed read, compile, and publish path. The Endpoint replies
only after an explicit terminal outcome. It uses the
[Behavior Traits](../../_SPEC/FORMAL_LEAN/policy-library/PilotGuarantees.lean)
for error delivery, status, call and effect authority, real success,
and failure settlement. It makes no idempotency claim.

The inherited C200 Method Standards apply to C213 and its source.
They remain outside the Boundaries, Contract, and Solution declarations.
The [rule inventory](../../_SPEC/FORMAL_LEAN/README.md#programmatic-beta-rules)
lists the Drafts and their evidence.

## Exact Spec references

- [AN-S-5359@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5359@2-draft-SPEC-ENTRY_MANIFEST--rebuild-model.md) · rebuild_model
- [AN-S-5416@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5416@2-draft-SPEC-ENTRY_MANIFEST--bootstrap-model.md) · bootstrap_model
