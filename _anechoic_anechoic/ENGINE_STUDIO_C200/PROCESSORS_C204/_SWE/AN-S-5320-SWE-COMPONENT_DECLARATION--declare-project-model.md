---
atom_family: SPEC
atom_id: AN-S-5320
container:
  component: C204
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 6
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5320@5
---

## Summary

Declare Project Model

## Purpose

Publish the applicable Model and resolved Templates for the Project.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C213"
  parent := "C204"
  name := "Project Model"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
  order_number := some 1
  execution := some "In-Process"
```

## Formal Access

```lean
import DatabaseFailure
import EndpointContracts
import BehaviorTraits

open Anechoic.Programmatic FormalSpec FormalSpec.Api

namespace ModelCompiler
namespace Contract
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
end Contract
end ModelCompiler
```

## Formal Contract

```lean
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
