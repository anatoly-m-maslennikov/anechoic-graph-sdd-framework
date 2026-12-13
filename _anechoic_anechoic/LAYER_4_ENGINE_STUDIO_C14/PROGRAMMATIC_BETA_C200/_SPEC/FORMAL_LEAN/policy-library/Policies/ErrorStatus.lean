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
