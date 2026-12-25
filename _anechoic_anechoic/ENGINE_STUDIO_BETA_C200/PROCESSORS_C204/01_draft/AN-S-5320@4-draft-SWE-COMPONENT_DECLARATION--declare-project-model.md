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
  status: draft
  version: 4
  updated_at: '2026-12-23T11:00:06Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5320@3
  - AN-S-5320@2
---

## Summary

Declare Project Model

## Purpose

Publish the applicable Model and resolved Templates for the Project.
C213 exclusively owns creation, alteration, and row writes for
`canon.mrt_model`, `canon.mrt_resolved_templates`, `canon.ops_model_applied`,
`canon.ops_model_attempts`, and `canon.ops_model_compile_issues`.

**Bootstrap mode (local).** Compile from an explicitly selected local input
set into local Model and resolved Template artifacts. Do not open the Project
database, create Canon tables, or record applied hashes, attempts, or issues
in it. Publish the local artifacts for the file-mode Structure build and
return local diagnostics. The existing `bootstrap_model` installer (EP37)
is a separate operation; no Canon file-mode build invokes it or otherwise
copies its outputs into the Project database as part of the build.

**Regular mode (database).** Read the admitted published Atoms and exact
input basis from the Project database. Schema Setup executes C213's declared
DDL only under C213's issued grant. `build_model` commits its Model,
Templates, and applied hashes together under that builder's writer.

Retain the extension-free joined build as a regression. For an admitted
Project extension, C213 consumes the exact retained Project Config input
publication, runs the same compiler, and publishes the effective Model,
resolved Templates and applied hashes. A Model basis change requires the
compiled validator paired with that exact output. Never skip a required
input or report the old Canonical Model as a successful extension build.

C213 owns read-only views of the committed Template catalog (including
section order and requirements) and resolved Relation declarations. Each
row includes the Model basis. Do not duplicate Model state, evaluate Lean
from a view, or treat a Relation declaration as instance-level authority.

Select the mode explicitly before work starts. Reuse the same Model compiler;
change the source and destination, not the semantic checks. Do not fall back
to the local mode on a DB failure or uncertain settlement.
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

## Formal Access

```lean
import DatabaseFailure
import EndpointContracts
import BehaviorTraits
import CanonExecutionMode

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
    "canon.ops_model_applied",
    "canon.ops_model_attempts",
    "canon.ops_model_compile_issues"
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

def modeWrites (mode : Endpoint.CanonExecutionMode.Mode) : List String :=
  Endpoint.CanonExecutionMode.dbWrites mode .model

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
