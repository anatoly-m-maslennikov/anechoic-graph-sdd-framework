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
  updated_at: '2026-12-16T16:49:59Z'
---
## Summary

Declare Project Model

## Purpose

Compile and validate the Active Project Model Manifests against the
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

## Component Contract

The reply status is `done` when the invocation ends. The result is
`success` or `fail`. Failure includes errors. Either result can include
warnings. The command runs within the Runtime instance admitted through
the Project Manifest. Each successful build commits the Model, Templates, and Last handled hashes
together. Success requires a confirmed commit for the same attempt,
input basis, and candidate. The commit receipt stays internal.

Database failures retain the C209 case, its database, table, or
transaction identity, and the trace. Use a structure mismatch when an
existing Model input check finds a difference from the declared table.
Report an unknown commit outcome with its transaction ID, preserve
confirmed effects, and end the invocation.

For an admitted build, bind the reply to its existing attempt ID using
the observed IPC exchange. Preserve the observed settlement when
forwarding that reply.

```lean
import DatabaseFailure
import EndpointContracts
import BehaviorTraits

open Anechoic.Programmatic FormalSpec FormalSpec.Api

namespace ModelCompiler

inductive BuildFailure where
  | database (failure : DatabaseFailure)
  | compile_failed
  | publish_failed
  | record_outcome_failed

namespace Contract

def is_unknown_commit : CallError BuildFailure → Bool
  | .internal_error (.database (.commit_outcome_unknown _)) _ => true
  | _ => false

def accepts_build_reply (attempt_id : String) (settlement : Settlement)
    (observed : ReplyObservation (Reply (CallError BuildFailure) Warning)) : Bool :=
  observed.matches attempt_id && observed.output.preserves_settlement is_unknown_commit settlement

def access : Api.Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  calls := []
  db.ro := ["atom_processor.mrt_atoms"]
  db.rw := [
    "canon.mrt_model",
    "canon.mrt_resolved_templates",
    "canon.ops_canon_applied",
    "canon.ops_canon_attempts",
    "canon.ops_canon_compile_issues"
  ]

def build_model (binding : IpcBinding) : IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "build_model"
  output := Reply (CallError BuildFailure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "Invalid build request")
  side_effects := .from_access (.db .rw)
  traits := [.classify_errors, .derive_status_from_errors, .reply_correlation,
    .preserve_settlement is_unknown_commit]
  caller := .any_component

end Contract
end ModelCompiler
```

## Solution

```lean
import ModelCompilerSolution

def component_solution := ModelCompiler.Solution.build_model
```

### Startup

Engine Runtime opens the Project through its Project Manifest and
installs the prebuilt Canonical Model during bootstrap.
An admitted `build_model` call reads the Project's Active Model
Manifests and Templates from `atom_processor.mrt_atoms`.

Start with the full Canonical Model. Add Project Config Manifests one
at a time using the same compiler, checks, and diagnostics. The
surviving Model is the full Project Model.
An empty Project Config roster produces the Canonical Model through
the same build and publication flow.

Project Config may add any Manifest kind admitted by the Canonical
Model. An added Template can target any Atom family. Validate each
Manifest against its declared Template and the effective Model. Keep
the identities and declarations already accepted.
The first valid contribution to each module wins. Skip rejected Manifests
and report warnings. If every Project Config Manifest is skipped,
publish the validated Canonical Model with those warnings. Exclude
ambiguous Project source paths with warnings.
Reject a malformed build request as `invalid_input` (HTTP 400).
Report compiler and database failures as `internal_error` (HTTP 500).
On a failed Project build, select the validated Canonical Model and
report the failure.
After validation succeeds, Canon publishes `mrt_model`,
`mrt_resolved_templates`, and the Model builder's `ops_canon_applied` rows
in one transaction. Canon records the attempt and diagnostics in a
separate transaction before the reply.

The Solution adopts [Build on Runtime triggers](../../01_draft/AN-S-5863@1-draft-SPEC-BEHAVIOR_TRAIT--build-on-runtime-triggers.md).
Runtime owns change detection and supplies the startup Model selection.
The builder processes the invocation's inputs through validation and
publication.

The [Model Engine Solution](../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
defines the read, compile, commit, record, and reply steps in order.
A read, compile, or commit failure goes to attempt recording and reply. It uses the
[Behavior Traits](../../_SPEC/FORMAL_LEAN/policy-library/PilotGuarantees.lean)
for error delivery, status, call and effect authority, real success,
and failure settlement. It makes no idempotency claim.

The Solution adopts [Use Declared Model](../../01_draft/AN-S-5860@1-draft-SPEC-BEHAVIOR_TRAIT--use-declared-model.md).
Resolve Template schemas, status rules, Relation declarations, and
Model-owned defaults from the admitted Model. Check implementation
dependencies and exercise changed and missing declarations before
claiming conformance.

The inherited C200 Method Standards apply to C213 and its source.
They remain outside the Boundaries, Contract, and Solution declarations.
The [rule inventory](../../_SPEC/FORMAL_LEAN/README.md#programmatic-beta-rules)
lists the Drafts and their evidence.

## Exact Spec references

- [AN-S-5359@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5359@2-draft-SPEC-ENTRY_MANIFEST--build-model.md) · build_model
- [AN-S-5416@2-draft](../PROJECT_MODEL_C213/01_draft/AN-S-5416@2-draft-SPEC-ENTRY_MANIFEST--bootstrap-model.md) · bootstrap_model
