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
  version: 7
  updated_at: '2026-12-26T00:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5320@6
---

## Summary

Declare Project Model

## Purpose

Publish the applicable Project Model and resolved Templates. C213 retains the
existing Project Model and local bootstrap scope: `bootstrap_model` (EP37) is
an installer only, and `build_model` (EP25) remains outside this declaration
change.

This revision specifies only the Canonical Model builder coordination seam.
Before a build, C213 requires the exact verified Active foundation and an L3
source/revision/dependency roster. A worker has one isolated elaboration for
an admitted source in a one-shot pass; its OS/compiler outcome is an IO
receipt premise, not a Lean assertion that the OS performed it. The warm
coordinator admits only exact dependency-order results through
`manifest_build.lean::apply_manifests`; this declaration deliberately does not
mirror that implementation.

A rejected, unavailable, duplicate, cyclic, missing, aborted, or unknown
result retains its diagnostic. Independently accepted declarations may be
retained for diagnostics, but are not a release acceptance and cannot export a
partial release package. A source-bound output receipt exists only after the
full exact roster and all required Lean checks complete.

For each affected Canonical Model, Project Model, Structure, and Architecture
stage, the coordinator first performs one one-shot pass. A failure enters
Debug and then Paused; the diagnostic identifies the concrete issue but does
not advance the stage. Only an explicit operator continuation after changed
input may continue in the surviving warm coordinator, retaining only exact
unchanged dependency-valid imports. It must neither retry an unchanged failure
nor replay an authored effect or an unknown write. If a changed module or an
imported definition invalidates an environment, that affected environment is
rebuilt in the same runtime. If the OS kills the coordinator, no in-memory
state is claimed and continuation is refused pending a new invocation.

Deterministic disposition and no-replay integration are separate obligations:
the former is the pure disposition of a recorded build; the latter is an
external effect-ledger/invocation control. This draft does not authorize
promotion, recovery past failure, or downstream advancement before a verified
completed stage.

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

## Formal Solution

```lean
import manifest_build

namespace Anechoic.Model.Stage2.C213

open Lean Anechoic.Model.Stage2

/-- The verified Active foundation is supplied by the admission boundary. -/
structure VerifiedActiveFoundation where
  entries : List ManifestDependencies
  verified : Bool

/-- The exact L3 input identity, revision, and already-parsed dependencies. -/
structure L3RosterEntry where
  source : ManifestSource
  revision : String
  dependencies : ManifestDependencies

/-- This is an IO receipt premise from the isolated worker, not a proof that
    an operating system process elaborated a source. -/
structure IsolatedWorkerReceipt where
  source : ManifestSource
  revision : String
  module_name : Name
  completed : Bool
  diagnostic : Option String

inductive BuilderPhase where
  | one_shot | debug | paused | changed_input_continue | completed
  deriving BEq

inductive OutputDisposition where
  | withheld
  | source_bound_receipt (accepted : List ManifestDependencies)

/-- No-replay is deliberately separate from disposition: it is implemented by
    the invocation/effect ledger, never inferred from a successful elaboration. -/
structure NoReplayIntegration where
  invocation_id : String
  unchanged_failure_replayed : Bool
  authored_effect_replayed : Bool
  unknown_write_replayed : Bool

private def same_dependencies (left right : ManifestDependencies) : Bool :=
  left.source == right.source && left.module_name == right.module_name &&
    left.imports == right.imports && left.parent == right.parent

private def exact_members {α : Type} (same : α → α → Bool) (expected observed : List α) : Bool :=
  expected.length == observed.length && expected.all (fun entry => observed.any (same entry))

private def receipt_matches (entry : L3RosterEntry) (receipt : IsolatedWorkerReceipt) : Bool :=
  receipt.completed && receipt.diagnostic.isNone &&
    receipt.source == entry.source && receipt.revision == entry.revision &&
    receipt.module_name == entry.dependencies.module_name

def exact_precondition (foundation : VerifiedActiveFoundation) (roster : List L3RosterEntry) : Bool :=
  let allEntries := foundation.entries ++ roster.map (·.dependencies)
  foundation.verified && !foundation.entries.isEmpty && !roster.isEmpty &&
    (allEntries.map (·.source.path)).Nodup && (allEntries.map (·.module_name)).Nodup &&
    roster.all (fun entry => entry.source == entry.dependencies.source && !entry.revision.isEmpty)

def full_exact_roster (roster : List L3RosterEntry) (build : ManifestBuild α ε) : Bool :=
  build.stopped.isNone && build.skipped.isEmpty &&
    (build.accepted.map (·.module_name)).Nodup &&
    exact_members same_dependencies (roster.map (·.dependencies)) build.accepted

def exact_worker_receipts (roster : List L3RosterEntry) (receipts : List IsolatedWorkerReceipt) : Bool :=
  roster.length == receipts.length && (roster.map (·.dependencies.module_name)).Nodup &&
    roster.all (fun entry => receipts.any (receipt_matches entry))

/-- Calls the implementation authority exactly once per candidate selection;
    its dependency ordering, duplicate, unavailable, rejection, and stop
    semantics are those of `apply_manifests`, not a local reconstruction. -/
def one_shot {α β ε : Type} (foundation : VerifiedActiveFoundation)
    (roster : List L3RosterEntry) (candidates : List (ManifestDependencies × β))
    (initial : α) (apply : α → ManifestDependencies → β → IO (ManifestStep α ε)) :
    IO (Option (ManifestBuild α ε)) := do
  if !exact_precondition foundation roster then return none
  let expected := roster.map (·.dependencies)
  if candidates.length != expected.length ||
      !(List.zip expected (candidates.map Prod.fst)).all (fun pair => same_dependencies pair.1 pair.2) then
    return none
  return some (← apply_manifests foundation.entries (foundation.entries ++ expected) candidates initial apply)

/-- A completed receipt is possible only for the complete exact roster and
    required Lean checks. Independent diagnostic retention remains withheld. -/
def disposition (required_lean_checks : Bool) (roster : List L3RosterEntry)
    (receipts : List IsolatedWorkerReceipt) (build : ManifestBuild α ε) : OutputDisposition :=
  if required_lean_checks && exact_worker_receipts roster receipts && full_exact_roster roster build then
    .source_bound_receipt build.accepted
  else .withheld

/-- Passing receipts cannot substitute for the required executable Lean checks. -/
theorem unchecked_build_withheld (roster : List L3RosterEntry)
    (receipts : List IsolatedWorkerReceipt) (build : ManifestBuild α ε) :
    disposition false roster receipts build = .withheld := by
  simp [disposition]

/-- A fatal worker or admission stop prevents publication irrespective of
    which earlier declarations compiled successfully. -/
theorem stopped_build_withheld (checks : Bool) (roster : List L3RosterEntry)
    (receipts : List IsolatedWorkerReceipt) (build : ManifestBuild α ε)
    (error : ε) (stopped : build.stopped = some error) :
    disposition checks roster receipts build = .withheld := by
  simp [disposition, full_exact_roster, stopped]

def continuation_admitted (coordinator_survives : Bool) (phase : BuilderPhase)
    (changed_input : Bool) (imports_still_exact : Bool) (environment_rebuilt : Bool)
    (replay : NoReplayIntegration) : Bool :=
  coordinator_survives && phase == .paused && changed_input && imports_still_exact &&
    environment_rebuilt && !replay.unchanged_failure_replayed &&
    !replay.authored_effect_replayed && !replay.unknown_write_replayed

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"C213 Canonical Model control failed: {name}")

private def entry (path : String) (module_name : Name) (parent : Option ManifestSource := none) :
    ManifestDependencies := ⟨⟨path, some s!"{path}@1"⟩, module_name, [], parent⟩

private def foundation : VerifiedActiveFoundation := ⟨[entry "foundation.md" `Foundation], true⟩
private def roster (dependency : ManifestDependencies) : L3RosterEntry :=
  ⟨dependency.source, "1", dependency⟩

private def receipt (dependency : ManifestDependencies) : IsolatedWorkerReceipt :=
  ⟨dependency.source, "1", dependency.module_name, true, none⟩

private def controlled_apply (state : Nat) (_ : ManifestDependencies) (control : String) :
    IO (ManifestStep Nat String) :=
  match control with
  | "skip" => pure (.rejected "worker rejected declaration")
  | "fatal" => pure (.stopped "worker aborted")
  | _ => pure (.accepted (state + 1))

/-! Focused controls exercise the real `apply_manifests` seam: positive,
    missing dependency, diagnostic skip, duplicate, and fatal stop. -/
#eval show IO Unit from do
  let positive := entry "positive.md" `Positive
  let some built ← one_shot foundation [roster positive] [(positive, "ok")] 0 controlled_apply
    | throw (IO.userError "positive precondition was refused")
  require "positive one-shot result" (built.accepted.length == 1 && built.skipped.isEmpty &&
    built.stopped.isNone && match disposition true [roster positive] [receipt positive] built with
      | .source_bound_receipt _ => true
      | .withheld => false)
  let baseSource := (entry "foundation.md" `Foundation).source
  let provider := entry "provider.md" `Provider (some baseSource)
  let consumer := { entry "consumer.md" `Consumer with imports := [`Provider] }
  let expected := [roster consumer, roster provider]
  let some ordered ← one_shot foundation expected [(consumer, "ok"), (provider, "ok")] 0 controlled_apply
    | throw (IO.userError "ordered precondition was refused")
  require "foundation visible and dependency order independent of roster order"
    (ordered.accepted.map (·.module_name) == [`Provider, `Consumer] &&
      full_exact_roster expected ordered && exact_worker_receipts expected [receipt provider, receipt consumer])
  let forged := { ordered with accepted := [{ provider with module_name := `Wrong }, consumer] }
  require "same source path cannot substitute a different compiled module" (!full_exact_roster expected forged)
  let missing := entry "missing.md" `Missing (some ⟨"absent.md", some "AN-S-absent@1"⟩)
  let some missing_result ← one_shot foundation [roster missing] [(missing, "ok")] 0 controlled_apply
    | throw (IO.userError "missing precondition was refused")
  require "missing dependency is diagnostic-only" (missing_result.accepted.isEmpty &&
    missing_result.skipped.length == 1 && match disposition true [roster missing] [receipt missing] missing_result with
      | .withheld => true
      | .source_bound_receipt _ => false)
  let skipped := entry "skip.md" `Skipped
  let some skipped_result ← one_shot foundation [roster skipped] [(skipped, "skip")] 0 controlled_apply
    | throw (IO.userError "skip precondition was refused")
  require "rejection is diagnostic-only" (skipped_result.accepted.isEmpty && skipped_result.skipped.length == 1)
  let duplicate := entry "duplicate.md" `Positive
  let duplicate_result ← apply_manifests [positive] [duplicate] [(duplicate, "ok")] 0 controlled_apply
  require "duplicate is diagnostic-only" (duplicate_result.accepted.isEmpty &&
    duplicate_result.skipped.length == 1)
  let fatal := entry "fatal.md" `Fatal
  let some fatal_result ← one_shot foundation [roster fatal] [(fatal, "fatal")] 0 controlled_apply
    | throw (IO.userError "fatal precondition was refused")
  require "fatal stop withholds output" (fatal_result.stopped == some "worker aborted" &&
    match disposition true [roster fatal] [receipt fatal] fatal_result with
      | .withheld => true
      | .source_bound_receipt _ => false)

end Anechoic.Model.Stage2.C213
```
