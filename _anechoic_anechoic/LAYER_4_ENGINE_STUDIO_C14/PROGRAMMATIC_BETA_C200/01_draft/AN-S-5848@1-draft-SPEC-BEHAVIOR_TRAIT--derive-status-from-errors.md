---
atom_family: SPEC
atom_id: AN-S-5848
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.222307+00:00'
---

## Summary

Derive status from errors

## Purpose

An execution report derives Failed from a nonempty error list
and Done from an empty one. In an API reply with separate completion and
result, Done denotes completion and the result is success or fail.
Either result can include warnings. The confirmed-success rule governs
what evidence supports success.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

inductive Status where
  | done
  | failed
  deriving DecidableEq, Repr

def Report.status (report : Report Error Warning) : Status :=
  if report.errors.isEmpty then .done else .failed

theorem Report.failed_iff_errors (report : Report Error Warning) :
    report.status = .failed ↔ report.errors ≠ [] := by
  rcases report with ⟨errors, warnings⟩
  cases errors <;> simp [Report.status]

theorem Report.done_iff_no_errors (report : Report Error Warning) :
    report.status = .done ↔ report.errors = [] := by
  rcases report with ⟨errors, warnings⟩
  cases errors <;> simp [Report.status]

def derive_status_from_errors (Error Warning : Type) : Guarantee Input where
  trait := fun _ => ULift.{1} (PLift (∀ report : Report Error Warning,
    report.status = .done ↔ report.errors = []))
  evidence := ⟨⟨Report.done_iff_no_errors⟩⟩

def Execution.to_reply (execution : Execution Error Warning Effect) : CallReply Error Warning Effect :=
  match execution.reply.errors with
  | [] => .done execution.confirmed_effects execution.reply.warnings
  | first :: rest => .failed ⟨first, rest⟩ execution.confirmed_effects execution.reply.warnings

def Api.Trait.derive_status_from_errors {Error Warning : Type} : Api.Trait (Api.Reply Error Warning) where
  name := "derive_status_from_errors"
  guarantee := FormalSpec.derive_status_from_errors Error Warning

end FormalSpec
```
