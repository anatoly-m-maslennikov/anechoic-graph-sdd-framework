import Lean

/-! Candidate Studio claim derived from AN-S-5422. Not an Active Policy Atom. -/

namespace BoundRegressionEvidence

open Lean

inductive EvidenceKind where
  | kernelProof
  | interpreterComparison
  | staticCheck
  | nativeObservation
  deriving DecidableEq, FromJson

structure Binding where
  atomRevision : String
  atomDigest : String
  obligation : String
  evidenceKind : EvidenceKind
  leanVersion : String
  baselineDigest : String
  defectDigest : String
  deriving DecidableEq, FromJson

inductive Outcome where
  | passed
  | rejected (obligation : String)
  | blocked
  | skipped
  deriving DecidableEq, FromJson

structure Receipt where
  binding : Binding
  validControl : Outcome
  defectControl : Outcome
  deriving FromJson

def review (expected : Binding) (receipt : Receipt) : String :=
  if receipt.binding != expected then "binding_mismatch"
  else if receipt.validControl != .passed then "valid_control_not_passed"
  else if receipt.defectControl != .rejected expected.obligation then "defect_control_not_rejected_at_obligation"
  else "verified"

end BoundRegressionEvidence
