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

Report Failed when the invocation has at least one error and Done when it
has none. Either report can contain warnings. The conclusion that a Done
report represents real work follows from the separate confirmed-success
rule.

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

end FormalSpec
```
