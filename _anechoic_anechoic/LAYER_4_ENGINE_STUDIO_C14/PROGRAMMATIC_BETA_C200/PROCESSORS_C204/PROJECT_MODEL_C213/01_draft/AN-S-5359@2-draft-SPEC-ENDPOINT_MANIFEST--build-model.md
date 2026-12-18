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

Publish the validated Model and Templates for the admitted Project Runtime.
Read active Project Config Manifests from the committed Atom projection.
Any Component can call this Endpoint. Return its outcome, warnings,
and errors after Canon records the build attempt and diagnostics.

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
/-
Startup

Engine Runtime opens the Project through its Project Manifest and uses
the committed Model for Atom projection. It initializes the shipped
Canonical Model only when the opened database lacks a Model.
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
in one transaction. Canon commits the pending attempt before compiling. It updates the same
row and records its diagnostics before the reply.

The Solution adopts Build on Runtime triggers.
Runtime owns change detection and supplies the startup Model selection.
The builder processes the invocation's inputs through validation and
publication.

The [Model Engine Solution](../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
defines the read, compile, commit, record, and reply steps in order.
A read, compile, or commit failure goes to attempt recording and reply. It uses the
[Behavior Traits](../../_SPEC/FORMAL_LEAN/policy-library/PilotGuarantees.lean)
for error delivery, status, call and effect authority, real success,
and failure settlement. It makes no idempotency claim.

The Solution adopts Use Declared Model.
Resolve Template schemas, status rules, Relation declarations, and
Model-owned defaults from the admitted Model. Check implementation
dependencies and exercise changed and missing declarations before
claiming conformance.

The inherited C200 Method Standards apply to C213 and its source.
They remain outside the Boundaries, Contract, and Solution declarations.
The [rule inventory](../../_SPEC/FORMAL_LEAN/README.md#programmatic-beta-rules)
lists the Drafts and their evidence.

### Applicable Model hash

C213 computes SHA-256 over the canonical serialization of the full
applicable Model and resolved Templates. This includes effective
declarations, validation rules, and derived formulas that C217 uses.
The input excludes diagnostic text, timestamps, and Atom prose.
The published Model and Template rows share this basis. C213 computes it before
the publication transaction and uses the value from the confirmed publication in
its internal Runtime receipt. A missing or invalid digest fails the build before
the Model tables change.

C201 compares that hash with the basis of the committed Atom projection.
A changed rule can require re-projection even when the generated SQL
schema has the same columns. A matching hash lets downstream readers
reuse the current projection.

### Attempt admission

The builder pins the published inputs. It commits one pending attempt row
before it compiles or publishes. Runtime accepts the dispatch on that
receipt. Canon settles that same row and its diagnostics before it replies.

### Terminal outcomes

- **Success.** Publish the validated Model, resolved Templates, and
  Last handled hashes in one transaction. Verify the commit receipt
  against the attempt ID, input basis, and candidate.
  If every Project Config Manifest is skipped, publish the Canonical Model
  with the source warnings.
- **Failure.** Return one failure report containing all reported errors,
  including read, compiler, Canonical validation, or publication failures.
  A compiler outage ends the build with an internal error
  and includes any earlier warnings. If Project compilation fails after
  Canonical validation, select the validated Canonical Model for serving.
  A failure while validating the Canonical basis keeps the startup
  selection. In either case, the failed compilation leaves the published
  tables unchanged.
- **Database failure.** Forward the typed error with its trace.
  A `commit_outcome_unknown` error keeps its transaction ID and ends the
  invocation with the effects already confirmed.

Both results use status `done` and may include warnings. The Model Engine
keeps the database receipt and sends its Model hash in the internal Runtime
completion.

The [typed Solution](../../../_SPEC/FORMAL_LEAN/policy-library/ModelCompilerSolution.lean)
validates the build before publication. Preserve warnings on
either outcome. A build error never retries the request, reports a
different Model as the result, or runs application undo.
-/

def entrySolution := Anechoic.CanonModelEndpoint.build_model
```
