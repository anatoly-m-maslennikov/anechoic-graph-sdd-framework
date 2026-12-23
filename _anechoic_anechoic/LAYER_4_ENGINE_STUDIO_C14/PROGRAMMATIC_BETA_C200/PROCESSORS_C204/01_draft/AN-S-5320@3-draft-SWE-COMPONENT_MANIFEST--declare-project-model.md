---
atom_family: SPEC
atom_id: AN-S-5320
container:
  component: C204
tier: 1
context:
  template: component_manifest
  viewpoint: SWE
state:
  status: draft
  version: 3
  updated_at: '2026-12-23T03:48:32Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5320@2
---

## Summary

Declare Project Model

## Purpose

Publish the applicable Model and resolved Templates for the Project.
C213 exclusively owns creation, alteration, and row writes for
`canon.mrt_model`, `canon.mrt_resolved_templates`, `canon.ops_model_applied`,
`canon.ops_model_attempts`, and `canon.ops_model_compile_issues`.

Schema Setup executes C213's declared DDL only under C213's issued grant.
`build_model` commits its Model, Templates, and applied hashes together.
Attempts and compile issues use the C213-specific tables; another builder
cannot write them. Runtime reads the applied hashes but cannot mutate them.
The previous shared `canon.ops_canon_*` records are not writer targets for
this revision.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C213"
  parent := "C204"
  name := "Project Model"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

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
    "canon.ops_model_applied",
    "canon.ops_model_attempts",
    "canon.ops_model_compile_issues"
  ]

def build_model (binding : IpcBinding) : IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  input := .call "build_model"
  output := Reply (CallError BuildFailure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "Invalid build request")
  side_effects := .from_access (.db .rw)
  traits := [.derive_status_from_errors, .reply_correlation,
    .preserve_settlement is_unknown_commit]
  caller := .any_component

end Contract
end ModelCompiler
```
