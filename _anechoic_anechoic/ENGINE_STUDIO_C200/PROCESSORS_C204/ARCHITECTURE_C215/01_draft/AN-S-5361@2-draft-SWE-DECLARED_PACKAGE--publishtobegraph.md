---
atom_family: SPEC
atom_id: AN-S-5361
container:
  component: C215
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 2
  updated_at: '2026-12-26T00:00:00Z'
---

## Summary

publishToBeGraph

## Purpose

Publish the checked Formal Spec through C215's internal declared component API.

This is not an MCP or other public-tool endpoint: `publishToBeGraph` remains
an internal C215 API/import seam. It neither registers a public tool nor
changes the public tool catalog. In particular, it must not be added to
`Stage1ToolFrontier`; the required Stage 1 frontier remains exactly three
public tools. This Draft also does not admit a legacy/manual rebuild path.

Each call runs the existing C215 builder once against the exact checked basis:
the committed C213 Model, the committed C214 Structure derived from that
Model, and the applicable checked Policy and Behavior Trait templates. The
builder must reject a missing, mixed, or unchecked basis and must obtain the
Formal Access, Contract, and Solution declarations from the admitted active
snapshot. C215 owns the DDL, `canon.mrt_formal_spec` publication, and
`canon.ops_formal_spec_applied` receipt rows. C215 submits its owner batch
through C209, and C202 settles the native transaction. A publication replaces
the Formal Spec and applied hashes together only after the builder succeeds.

The Project Runtime is required to compare published hashes with their C215
owner-applied hashes every 100 ms and invoke a builder only for newly eligible
work. It must not retry a refusal, failure, or unknown settlement. This Draft
specifies that required handoff, but does not claim it has produced a Runtime
receipt or a typed C215 publication receipt: those receipts are not currently
represented by the C215 API below. Likewise, the current typed basis names the
Model, Structure, and declaration snapshot, while policy/trait template
admission is checked by compilation rather than represented as separately
hashed typed basis fields. Promotion requires evidence for those gaps.

Components expose their declared APIs and imports. This declaration adds no
caller-identity allowlist.

## Formal Identity

```lean
import C215
import SolutionImports

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open FormalSpec.Api CanonBuilder

def endpoint_identity : EndpointIdentity := ⟨.architecture, "publishToBeGraph", some .background⟩
def endpoint_id : String := "EP27"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := FormalSpecBuilder.access
```

## Formal Contract

```lean
def publishToBeGraph (binding : IpcBinding) : IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "publishToBeGraph"
  output := BuildReply
  typed_errors := FormalSpec.Api.Reply.typed_errors (.invalid_input "Invalid Formal Spec build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation, .preserve_settlement is_unknown_commit]
  caller := .any_component
```

## Formal Solution

```lean
namespace publishToBeGraph

@[imports]
def imports : FormalSpec.SolutionImports := [.db_adapter .ro, .db_adapter .rw]

end publishToBeGraph

example : publishToBeGraph.imports.within FormalSpecBuilder.access = true := by
  decide

@[endpoint]
def publishToBeGraph (invocation : Invocation FormalSpecBuilder.Basis) :
    BuildSolution invocation FormalSpecBuilder.Candidate where
  owner := .architecture
  work := .architecture invocation.basis.published_model invocation.basis.published_structure invocation.basis.declaration_snapshot
  candidate_warnings := FormalSpecBuilder.Candidate.warnings
  publication :=
    read_inputs Anechoic.CanonAtomInputs.architecture fun inputs =>
      compile_inputs inputs fun checked_specs =>
        commit_publication_and_applied_hashes checked_specs FormalSpecBuilder.access
```
